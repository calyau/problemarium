use crate::collection::{Attachment, Inventory};
use crate::config::Config;
use crate::directory::Directory;
use crate::discovery::{attachment_records, discover, discover_at};
use crate::error::{BuildCounts, ErrorCode, ProblemariumError, Stage, io_error};
use crate::latex::{normalize_geometry, write_driver, write_inventory};
use crate::render::{TeXInfo, render};
use crate::validation::validate;
use serde::Serialize;
use serde_json::json;
use sha2::{Digest, Sha256};
use std::collections::BTreeMap;
use std::fs::{self, File};
use std::io::Write;
use std::path::{Component, Path, PathBuf};
use std::sync::Arc;
use std::sync::atomic::{AtomicBool, Ordering};
use std::time::UNIX_EPOCH;
use tempfile::Builder;

#[derive(Debug, Clone)]
pub struct BuildRequest {
    pub config: Config,
    pub output: PathBuf,
    pub generate_only: bool,
}

#[derive(Debug, Clone, Serialize)]
pub struct Artifact {
    pub role: String,
    pub path: String,
    pub sha256: String,
}

#[derive(Debug, Clone, Serialize)]
pub struct BuildResult {
    pub output: PathBuf,
    pub rendered: bool,
    pub topics: usize,
    pub problems: usize,
    pub attachments: usize,
    pub artifacts: Vec<Artifact>,
}

#[derive(Debug, Clone, Default)]
pub struct Cancellation {
    interrupt: Arc<AtomicBool>,
    terminate: Arc<AtomicBool>,
}

impl Cancellation {
    pub fn new() -> Self {
        Self::default()
    }
    pub fn request_interrupt(&self) {
        self.interrupt.store(true, Ordering::SeqCst);
    }
    pub fn request_terminate(&self) {
        self.terminate.store(true, Ordering::SeqCst);
    }
    pub(crate) fn signal(&self) -> Option<i32> {
        if self.terminate.load(Ordering::SeqCst) {
            Some(15)
        } else if self.interrupt.load(Ordering::SeqCst) {
            Some(2)
        } else {
            None
        }
    }
    pub fn interrupt_flag(&self) -> Arc<AtomicBool> {
        Arc::clone(&self.interrupt)
    }
    pub fn terminate_flag(&self) -> Arc<AtomicBool> {
        Arc::clone(&self.terminate)
    }
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub(crate) struct CensusEntry {
    kind: &'static str,
    mode: u32,
    size: u64,
    modified_ns: u128,
    sha256: String,
    #[cfg(unix)]
    device: u64,
    #[cfg(unix)]
    inode: u64,
}

pub(crate) type Census = BTreeMap<String, CensusEntry>;

pub(crate) fn build(
    request: &BuildRequest,
    cancel: &Cancellation,
) -> Result<BuildResult, ProblemariumError> {
    if let Some(signal) = cancel.signal() {
        return Err(ProblemariumError::new(
            ErrorCode::Cancelled,
            Stage::Arguments,
            format!("build cancelled by signal {signal}"),
            None,
        )
        .with_signal(signal));
    }
    let output = utf8_path(&request.output, "output")?;
    let final_output = canonical_target(&output)?;
    let source_root = fs::canonicalize(request.config.source_root()).map_err(|e| {
        io_error(
            ErrorCode::Io,
            Stage::Snapshot,
            "cannot canonicalize source root",
            request.config.source_root(),
            e,
        )
    })?;
    validate_output_location(&final_output, &source_root, &request.config)?;
    let parent = final_output
        .parent()
        .ok_or_else(|| {
            ProblemariumError::new(
                ErrorCode::Io,
                Stage::Arguments,
                "output has no parent directory",
                Some(final_output.clone()),
            )
        })?
        .to_path_buf();
    let parent_handle = Directory::open_or_create_absolute(&parent).map_err(|e| {
        io_error(
            ErrorCode::Io,
            Stage::Snapshot,
            "cannot safely open or create output parent",
            &parent,
            e,
        )
    })?;
    let canonical_parent = parent_handle.verified_path().map_err(|e| {
        io_error(
            ErrorCode::Io,
            Stage::Snapshot,
            "cannot resolve held output parent",
            &parent,
            e,
        )
    })?;
    let output_name = final_output
        .file_name()
        .ok_or_else(|| {
            ProblemariumError::new(
                ErrorCode::Argument,
                Stage::Arguments,
                "output must name a new directory",
                Some(final_output.clone()),
            )
        })?
        .to_os_string();
    if fs::symlink_metadata(&final_output).is_ok() {
        return Err(ProblemariumError::new(
            ErrorCode::OutputExists,
            Stage::Arguments,
            "output already exists (including symlink)",
            Some(final_output),
        ));
    }
    let initial_parent_metadata = parent_handle.metadata().map_err(|e| {
        io_error(
            ErrorCode::Io,
            Stage::Snapshot,
            "cannot inspect output parent handle",
            &canonical_parent,
            e,
        )
    })?;
    let mut selected_stage_name = None;
    let temp = Builder::new()
        .prefix(".problemarium-build-")
        .disable_cleanup(true)
        .make_in(&canonical_parent, |candidate| {
            let name = candidate.file_name().ok_or_else(|| {
                std::io::Error::new(
                    std::io::ErrorKind::InvalidInput,
                    "stage candidate has no basename",
                )
            })?;
            rustix::fs::mkdirat(
                parent_handle.file(),
                name,
                rustix::fs::Mode::from_raw_mode(0o700),
            )
            .map_err(std::io::Error::from)?;
            let fd = rustix::fs::openat(
                parent_handle.file(),
                name,
                rustix::fs::OFlags::RDONLY
                    | rustix::fs::OFlags::DIRECTORY
                    | rustix::fs::OFlags::NOFOLLOW
                    | rustix::fs::OFlags::CLOEXEC,
                rustix::fs::Mode::empty(),
            )
            .map_err(std::io::Error::from)?;
            selected_stage_name = Some(name.to_os_string());
            Ok(File::from(fd))
        })
        .map_err(|e| {
            io_error(
                ErrorCode::Io,
                Stage::Snapshot,
                "cannot create private sibling staging directory",
                &canonical_parent,
                e,
            )
        })?;
    let stage_name = selected_stage_name.ok_or_else(|| {
        ProblemariumError::new(
            ErrorCode::Io,
            Stage::Snapshot,
            "tempfile did not invoke the descriptor-relative stage creator",
            Some(canonical_parent.clone()),
        )
    })?;
    let stage = canonical_parent.join(&stage_name);
    let stage_directory = Directory::from_file(temp.into_file(), stage.clone());
    let result = build_in_stage(
        &request.config,
        &stage_directory,
        &final_output,
        request.generate_only,
        cancel,
    );
    let result = match result {
        Ok(result) => result,
        Err(error) => return Err(attach_verified_stage(error, &stage_directory)),
    };
    let counts = BuildCounts {
        topics: result.topics,
        problems: result.problems,
        attachments: result.attachments,
    };
    if let Some(signal) = cancel.signal() {
        return Err(attach_verified_stage(
            ProblemariumError::new(
                ErrorCode::Cancelled,
                Stage::Publication,
                format!("build cancelled by signal {signal}"),
                Some(final_output),
            )
            .with_signal(signal)
            .with_counts(counts),
            &stage_directory,
        ));
    }
    let current_parent_metadata = fs::metadata(&canonical_parent).map_err(|e| {
        attach_verified_stage(
            io_error(
                ErrorCode::Io,
                Stage::Publication,
                "cannot recheck output parent",
                &canonical_parent,
                e,
            )
            .with_counts(counts),
            &stage_directory,
        )
    })?;
    if !same_identity(&initial_parent_metadata, &current_parent_metadata) {
        return Err(attach_verified_stage(
            ProblemariumError::new(
                ErrorCode::Io,
                Stage::Publication,
                "output parent identity changed during build",
                Some(canonical_parent),
            )
            .with_counts(counts),
            &stage_directory,
        ));
    }
    let stage_entry_matches = parent_handle
        .names_same_directory(&stage_name, &stage_directory)
        .map_err(|error| {
            attach_verified_stage(
                io_error(
                    ErrorCode::Io,
                    Stage::Publication,
                    "cannot verify the held staging directory entry",
                    &canonical_parent.join(&stage_name),
                    error,
                )
                .with_counts(counts),
                &stage_directory,
            )
        })?;
    if !stage_entry_matches {
        return Err(attach_verified_stage(
            ProblemariumError::new(
                ErrorCode::Io,
                Stage::Publication,
                "staging basename no longer names the held private directory; refusing publication",
                Some(canonical_parent.join(&stage_name)),
            )
            .with_counts(counts),
            &stage_directory,
        ));
    }
    let final_name = output_name;
    match rustix::fs::renameat_with(
        parent_handle.file(),
        &stage_name,
        parent_handle.file(),
        &final_name,
        rustix::fs::RenameFlags::NOREPLACE,
    ) {
        Ok(()) => {
            verify_published_entry(&parent_handle, &final_name, &stage_directory).map_err(|error| {
                attach_verified_stage(
                    io_error(
                        ErrorCode::Io,
                        Stage::Publication,
                        "cannot verify the directory installed at the output destination",
                        &canonical_parent.join(&final_name),
                        error,
                    )
                    .with_counts(counts),
                    &stage_directory,
                )
            })?;
            let parent_after = fs::metadata(&canonical_parent).map_err(|error| {
                attach_verified_stage(
                    io_error(
                        ErrorCode::Io,
                        Stage::Publication,
                        "cannot recheck output parent after publication",
                        &canonical_parent,
                        error,
                    )
                    .with_counts(counts),
                    &stage_directory,
                )
            })?;
            if !same_identity(&initial_parent_metadata, &parent_after) {
                return Err(attach_verified_stage(
                    ProblemariumError::new(
                        ErrorCode::Io,
                        Stage::Publication,
                        "output parent pathname changed during atomic publication; inspect the retained directory location",
                        Some(canonical_parent),
                    )
                    .with_counts(counts),
                    &stage_directory,
                ));
            }
            Ok(BuildResult {
                output: final_output,
                ..result
            })
        }
        Err(error) if error == rustix::io::Errno::EXIST || error == rustix::io::Errno::NOTEMPTY => {
            Err(attach_verified_stage(ProblemariumError::new(
                ErrorCode::OutputExists,
                Stage::Publication,
                "another process created the output destination before publication",
                Some(final_output),
            )
            .with_counts(counts), &stage_directory))
        }
        Err(error)
            if error == rustix::io::Errno::NOSYS
                || error == rustix::io::Errno::OPNOTSUPP
                || error == rustix::io::Errno::INVAL =>
        {
            Err(attach_verified_stage(ProblemariumError::new(
                ErrorCode::PublicationUnsupported,
                Stage::Publication,
                format!(
                    "filesystem does not support atomic no-replace directory publication: {error}"
                ),
                Some(final_output),
            )
            .caused_by(error)
            .with_counts(counts), &stage_directory))
        }
        Err(error) => Err(attach_verified_stage(ProblemariumError::new(
            ErrorCode::Io,
            Stage::Publication,
            format!("cannot publish completed output: {error}"),
            Some(final_output),
        )
        .caused_by(error)
        .with_counts(counts), &stage_directory)),
    }
}

fn verify_published_entry(
    parent: &Directory,
    name: &std::ffi::OsStr,
    stage: &Directory,
) -> std::io::Result<()> {
    let published = parent.open_dir(name)?;
    if published.same_directory(stage)? {
        Ok(())
    } else {
        Err(std::io::Error::other(
            "published basename does not identify the held staging directory",
        ))
    }
}

fn build_in_stage(
    config: &Config,
    stage: &Directory,
    output: &Path,
    generate_only: bool,
    cancel: &Cancellation,
) -> Result<BuildResult, ProblemariumError> {
    let original_inventory = discover(config)?;
    let counts = BuildCounts {
        topics: original_inventory.topic_count(),
        problems: original_inventory.problem_count(),
        attachments: original_inventory
            .problems()
            .map(|problem| {
                problem.problem_scripts.len()
                    + problem.solution_scripts.len()
                    + problem.movies.len()
            })
            .sum(),
    };
    build_after_discovery(
        config,
        stage,
        output,
        generate_only,
        cancel,
        original_inventory,
    )
    .map_err(|error| error.with_counts(counts))
}

fn build_after_discovery(
    config: &Config,
    stage: &Directory,
    output: &Path,
    generate_only: bool,
    cancel: &Cancellation,
    original_inventory: Inventory,
) -> Result<BuildResult, ProblemariumError> {
    let stage_path = stage.display_path();
    let template_files = [
        original_inventory.header_path.clone(),
        original_inventory.placeholder_path.clone(),
    ];
    let attachments = attachment_records(
        &original_inventory,
        stage_path,
        config.download_template_parts(),
    )?;
    validate_output_layout(config, &attachments)?;
    let before = census(&original_inventory.collection_root, &template_files)?;
    let collection_relative = Path::new(&config.output().snapshot_root);
    let snapshot_collection = stage
        .create_directory_all(collection_relative)
        .map_err(|e| {
            io_error(
                ErrorCode::Io,
                Stage::Snapshot,
                "cannot create snapshot root",
                &stage_path.join(collection_relative),
                e,
            )
        })?;
    copy_tree_checked(&original_inventory.collection_root, &snapshot_collection)?;
    let book_relative = Path::new(&config.output().book_dir);
    let book_directory = stage.create_directory_all(book_relative).map_err(|e| {
        io_error(
            ErrorCode::Io,
            Stage::Snapshot,
            "cannot create output book directory",
            &stage_path.join(book_relative),
            e,
        )
    })?;
    let book = book_directory.display_path().to_path_buf();
    copy_file_checked_to(
        &original_inventory.header_path,
        &book_directory,
        Path::new(&config.collection().header),
    )?;
    copy_file_checked_to(
        &original_inventory.placeholder_path,
        &book_directory,
        Path::new(&config.collection().placeholder),
    )?;
    let after_copy = census_after(
        &original_inventory.collection_root,
        &template_files,
        "source changed or became unreadable during snapshot copy",
    )?;
    if before != after_copy {
        return Err(ProblemariumError::new(
            ErrorCode::SourceChanged,
            Stage::Snapshot,
            "selected inputs changed while the private snapshot was being created",
            Some(original_inventory.collection_root.clone()),
        ));
    }
    if let Some(signal) = cancel.signal() {
        return Err(ProblemariumError::new(
            ErrorCode::Cancelled,
            Stage::Snapshot,
            format!("build cancelled by signal {signal}"),
            None,
        )
        .with_signal(signal));
    }
    let snapshot_config = config.for_snapshot(stage_path.to_path_buf(), book.clone());
    let inventory = validate(discover_at(&snapshot_config, stage)?)?.into_inner();
    let snapshot_digest = digest_census(&before);
    let snapshot_attachments = attachment_records(
        &inventory,
        stage_path,
        snapshot_config.download_template_parts(),
    )?;
    if attachments != snapshot_attachments {
        return Err(ProblemariumError::new(
            ErrorCode::SourceChanged,
            Stage::Generation,
            "snapshot attachment bytes or destinations differ from the original census",
            Some(original_inventory.collection_root.clone()),
        ));
    }
    copy_attachments(&inventory, &snapshot_attachments, stage)?;
    let driver = stage_path.join(&config.output().driver);
    ensure_below(stage_path, &driver, "driver path")?;
    let header_bytes = book_directory
        .read_file(Path::new(&config.collection().header))
        .map_err(|e| {
            io_error(
                ErrorCode::Io,
                Stage::Generation,
                "cannot read selected TeX header from held snapshot",
                &book.join(&config.collection().header),
                e,
            )
        })?;
    write_driver(
        &inventory,
        &header_bytes,
        stage,
        Path::new(&config.output().driver),
    )?;
    let inventory_path = stage_path.join(&config.output().inventory);
    ensure_below(stage_path, &inventory_path, "inventory path")?;
    write_inventory(
        &inventory,
        &attachments,
        stage,
        Path::new(&config.output().inventory),
        &snapshot_digest,
    )?;
    let mut rendered = false;
    let mut tex_info: Option<TeXInfo> = None;
    if !generate_only {
        let driver_name = driver.strip_prefix(&book).map_err(|_| {
            ProblemariumError::new(
                ErrorCode::Config,
                Stage::Generation,
                "driver must be below book_dir",
                Some(driver.clone()),
            )
        })?;
        let driver_name = driver_name.to_str().ok_or_else(|| {
            ProblemariumError::new(
                ErrorCode::Encoding,
                Stage::Generation,
                "driver filename is not UTF-8",
                Some(driver.clone()),
            )
        })?;
        tex_info = Some(render(config, &book_directory, driver_name, cancel)?);
        let pdf_relative = Path::new(&config.output().pdf);
        let pdf = stage_path.join(pdf_relative);
        ensure_below(stage_path, &pdf, "PDF path")?;
        let pdf_bytes = stage.read_file(pdf_relative).map_err(|e| {
            io_error(
                ErrorCode::Render,
                Stage::Rendering,
                "pdflatex exited successfully but PDF is missing",
                &pdf,
                e,
            )
        })?;
        if pdf_bytes.is_empty() {
            return Err(ProblemariumError::new(
                ErrorCode::Render,
                Stage::Rendering,
                "pdflatex exited successfully but PDF is empty",
                Some(pdf),
            ));
        }
        let geometry = stage_path.join(&config.output().geometry);
        ensure_below(stage_path, &geometry, "geometry path")?;
        normalize_geometry(&book_directory, stage, Path::new(&config.output().geometry))?;
        rendered = true;
    }
    let after_render = census_after(
        &original_inventory.collection_root,
        &template_files,
        "source changed or became unreadable during rendering",
    )?;
    if before != after_render {
        return Err(ProblemariumError::new(
            ErrorCode::SourceChanged,
            Stage::Snapshot,
            "selected inputs changed during rendering",
            Some(original_inventory.collection_root.clone()),
        ));
    }
    if let Some(signal) = cancel.signal() {
        return Err(ProblemariumError::new(
            ErrorCode::Cancelled,
            Stage::Snapshot,
            format!("build cancelled by signal {signal}"),
            None,
        )
        .with_signal(signal));
    }
    let artifacts = enumerate_artifacts(stage, config, &attachments, rendered)?;
    write_build_record(
        stage, config, &inventory, &before, rendered, &tex_info, &artifacts,
    )?;
    let mut artifacts = artifacts;
    artifacts.push(artifact(
        stage,
        "build_record",
        Path::new("build-record.json"),
    )?);
    Ok(BuildResult {
        output: output.to_path_buf(),
        rendered,
        topics: inventory.topic_count(),
        problems: inventory.problem_count(),
        attachments: attachments.len(),
        artifacts,
    })
}

fn copy_attachments(
    inventory: &Inventory,
    attachments: &[Attachment],
    stage: &Directory,
) -> Result<(), ProblemariumError> {
    for attachment in attachments {
        let source = inventory.source_root.join(&attachment.source);
        let destination = Path::new(&attachment.destination);
        let anchor = inventory.source_anchor.as_ref().ok_or_else(|| {
            ProblemariumError::new(
                ErrorCode::Io,
                Stage::Generation,
                "snapshot inventory has no held source directory",
                Some(source.clone()),
            )
        })?;
        let relative = Path::new(&attachment.source);
        let bytes = anchor.read_file(relative).map_err(|e| {
            source_changed_error("cannot read attachment from held snapshot", &source, e)
        })?;
        let digest = format!("{:x}", Sha256::digest(&bytes));
        if digest != attachment.sha256 {
            return Err(ProblemariumError::new(
                ErrorCode::SourceChanged,
                Stage::Generation,
                "attachment bytes changed between inventory and export",
                Some(source),
            ));
        }
        let mode = anchor.file_mode(relative).map_err(|e| {
            source_changed_error("cannot inspect attachment in held snapshot", &source, e)
        })?;
        stage
            .write_file_exclusive(destination, &bytes, mode)
            .map_err(|e| {
                io_error(
                    ErrorCode::Io,
                    Stage::Generation,
                    "cannot create attachment destination exclusively",
                    &stage.display_path().join(destination),
                    e,
                )
            })?;
    }
    Ok(())
}

fn validate_output_layout(
    config: &Config,
    attachments: &[Attachment],
) -> Result<(), ProblemariumError> {
    let output = config.output();
    let mut files = vec![
        ("driver", PathBuf::from(&output.driver)),
        ("PDF", PathBuf::from(&output.pdf)),
        ("inventory", PathBuf::from(&output.inventory)),
        ("geometry", PathBuf::from(&output.geometry)),
        (
            "header template",
            PathBuf::from(&output.book_dir).join(&config.collection().header),
        ),
        (
            "placeholder template",
            PathBuf::from(&output.book_dir).join(&config.collection().placeholder),
        ),
        ("build record", PathBuf::from("build-record.json")),
    ];
    for pass in 1..=config.render().passes {
        files.push((
            "TeX pass log",
            PathBuf::from(&output.book_dir).join(format!("pdflatex-pass-{pass}.log")),
        ));
    }
    for attachment in attachments {
        files.push(("attachment", PathBuf::from(&attachment.destination)));
    }
    let snapshot = PathBuf::from(&output.snapshot_root);
    let book_dir = PathBuf::from(&output.book_dir);
    for (role, path) in &files {
        if path == &book_dir || book_dir.starts_with(path) {
            return Err(layout_error(
                format!("{role} file destination overlaps the output book directory"),
                path,
            ));
        }
        if path.starts_with(&snapshot) || snapshot.starts_with(path) {
            return Err(layout_error(
                format!("{role} destination overlaps the source snapshot"),
                path,
            ));
        }
    }
    for left in 0..files.len() {
        for right in left + 1..files.len() {
            let (left_role, left_path) = &files[left];
            let (right_role, right_path) = &files[right];
            if left_path == right_path
                || left_path.starts_with(right_path)
                || right_path.starts_with(left_path)
            {
                return Err(layout_error(
                    format!("configured {left_role} and {right_role} destinations overlap"),
                    right_path,
                ));
            }
        }
    }
    Ok(())
}

fn layout_error(message: String, path: &Path) -> ProblemariumError {
    ProblemariumError::new(
        ErrorCode::Config,
        Stage::Generation,
        message,
        Some(path.to_path_buf()),
    )
}

fn attach_verified_stage(mut error: ProblemariumError, stage: &Directory) -> ProblemariumError {
    let stale = stage.display_path().to_path_buf();
    match stage.verified_path() {
        Ok(actual) => {
            if let Some(path) = error.path.as_ref()
                && path.starts_with(&stale)
                && let Ok(relative) = path.strip_prefix(&stale)
            {
                error.path = Some(Box::new(actual.join(relative)));
            }
            error.message = error.message.replace(
                &stale.to_string_lossy().to_string(),
                &actual.to_string_lossy(),
            );
            error.retained_stage = Some(Box::new(actual));
        }
        Err(recovery_error) => {
            #[cfg(unix)]
            let identity = {
                use std::os::unix::fs::MetadataExt;
                stage
                    .metadata()
                    .map(|metadata| format!("dev={} ino={}", metadata.dev(), metadata.ino()))
                    .unwrap_or_else(|_| "identity unavailable".to_owned())
            };
            #[cfg(not(unix))]
            let identity = "identity unavailable".to_owned();
            if error
                .path
                .as_ref()
                .is_some_and(|path| path.starts_with(&stale))
            {
                error.path = None;
            }
            error.retained_stage = None;
            error.message.push_str(&format!(
                "; retained-stage path recovery failed for held object {identity}: {recovery_error}"
            ));
        }
    }
    error
}

fn enumerate_artifacts(
    stage: &Directory,
    config: &Config,
    attachments: &[Attachment],
    rendered: bool,
) -> Result<Vec<Artifact>, ProblemariumError> {
    let mut paths = vec![
        ("driver", PathBuf::from(&config.output().driver)),
        ("inventory", PathBuf::from(&config.output().inventory)),
    ];
    if rendered {
        paths.push(("pdf", PathBuf::from(&config.output().pdf)));
        paths.push(("geometry", PathBuf::from(&config.output().geometry)));
        for pass in 1..=config.render().passes {
            paths.push((
                "tex_log",
                PathBuf::from(&config.output().book_dir).join(format!("pdflatex-pass-{pass}.log")),
            ));
        }
    }
    for attachment in attachments {
        paths.push(("attachment", PathBuf::from(&attachment.destination)));
    }
    paths
        .into_iter()
        .map(|(role, path)| artifact(stage, role, &path))
        .collect()
}

fn artifact(stage: &Directory, role: &str, path: &Path) -> Result<Artifact, ProblemariumError> {
    let absolute = stage.display_path().join(path);
    let relative = path
        .to_str()
        .ok_or_else(|| {
            ProblemariumError::new(
                ErrorCode::Encoding,
                Stage::Reporting,
                "artifact path is not UTF-8",
                Some(absolute.clone()),
            )
        })?
        .replace('\\', "/");
    Ok(Artifact {
        role: role.to_owned(),
        path: relative,
        sha256: hash_file_at(stage, path, Stage::Reporting)?,
    })
}

fn write_build_record(
    stage: &Directory,
    config: &Config,
    inventory: &Inventory,
    census: &Census,
    rendered: bool,
    tex_info: &Option<TeXInfo>,
    artifacts: &[Artifact],
) -> Result<(), ProblemariumError> {
    let entries: Vec<_> = census
        .iter()
        .map(|(path, entry)| {
            json!({
                "path": path,
                "kind": entry.kind,
                "mode": entry.mode,
                "size": entry.size,
                "modified_ns": entry.modified_ns,
                "sha256": entry.sha256
            })
        })
        .collect();
    let record = json!({
        "schema_version": 1,
        "source_sha256": digest_census(census),
        "source_inputs": entries,
        "effective_config": {
            "collection": config.collection_name(),
            "source_root": config.source_root(),
            "collection_settings": {
                "enabled": config.collection().enabled,
                "validate_order_identifiers": config.collection().validate_order_identifiers,
                "root": config.collection().root,
                "identity_namespace": config.collection().identity_namespace,
                "directory_pattern": config.collection().directory_pattern,
                "exclude_directory_pattern": config.collection().exclude_directory_pattern,
                "primary_template": config.collection().primary_template,
                "solution_template": config.collection().solution_template,
                "encoding": config.collection().encoding,
                "script_extensions": config.collection().script_extensions,
                "movie_extensions": config.collection().movie_extensions,
                "exclude_attachment_pattern": config.collection().exclude_attachment_pattern,
                "solution_script_pattern": config.collection().solution_script_pattern,
                "template_dirs": config.collection().template_dirs,
                "selected_template_root": config.template_root(),
                "header": config.collection().header,
                "placeholder": config.collection().placeholder,
                "topic_display": {
                    "remove_order_prefix": config.collection().topic_display.remove_order_prefix,
                    "hyphens_to_spaces": config.collection().topic_display.hyphens_to_spaces
                }
            },
            "render": {"pdflatex": config.render().pdflatex, "passes": config.render().passes},
            "output": config.output(),
            "logging": {"level": config.logging_level(), "coloured": config.logging_coloured()}
        },
        "inventory": {"topics": inventory.topic_count(), "problems": inventory.problem_count()},
        "tools": {
            "generator": format!("problemarium-rust {}", env!("CARGO_PKG_VERSION")),
            "rustc": env!("BUILD_RUSTC_VERSION"),
            "pdflatex": tex_info,
        },
        "rendered": rendered,
        "artifacts": artifacts
    });
    let path = stage.display_path().join("build-record.json");
    let bytes = serde_json::to_vec_pretty(&record).map_err(|e| {
        ProblemariumError::new(
            ErrorCode::Io,
            Stage::Reporting,
            "cannot serialize build record",
            Some(path.clone()),
        )
        .caused_by(e)
    })?;
    stage
        .write_file_exclusive(Path::new("build-record.json"), &bytes, 0o644)
        .map_err(|e| {
            io_error(
                ErrorCode::Io,
                Stage::Reporting,
                "cannot write build record",
                &path,
                e,
            )
        })
}

pub(crate) fn census(
    collection: &Path,
    templates: &[PathBuf],
) -> Result<Census, ProblemariumError> {
    let mut result = BTreeMap::new();
    collect_tree(collection, collection, &mut result)?;
    for template in templates {
        let metadata = fs::symlink_metadata(template).map_err(|e| {
            io_error(
                ErrorCode::Io,
                Stage::Snapshot,
                "cannot inspect template input",
                template,
                e,
            )
        })?;
        if metadata.file_type().is_symlink() || !metadata.is_file() {
            return Err(ProblemariumError::new(
                ErrorCode::Input,
                Stage::Snapshot,
                "template input must be a regular non-symlink file",
                Some(template.clone()),
            ));
        }
        let label = format!(
            "template:{}",
            template
                .file_name()
                .and_then(|name| name.to_str())
                .unwrap_or("<non-utf8>")
        );
        result.insert(label, census_entry(template, &metadata)?);
    }
    Ok(result)
}

fn census_after(
    collection: &Path,
    templates: &[PathBuf],
    message: &str,
) -> Result<Census, ProblemariumError> {
    census(collection, templates).map_err(|cause| {
        ProblemariumError::new(
            ErrorCode::SourceChanged,
            Stage::Snapshot,
            format!("{message}: {}", cause.message),
            cause.path.as_deref().cloned(),
        )
        .caused_by(cause)
    })
}

fn source_changed_error(action: &str, path: &Path, cause: std::io::Error) -> ProblemariumError {
    ProblemariumError::new(
        ErrorCode::SourceChanged,
        Stage::Snapshot,
        format!("{action}: {cause}"),
        Some(path.to_path_buf()),
    )
    .caused_by(cause)
}

fn collect_tree(root: &Path, current: &Path, census: &mut Census) -> Result<(), ProblemariumError> {
    let mut entries = fs::read_dir(current)
        .map_err(|e| {
            io_error(
                ErrorCode::Io,
                Stage::Snapshot,
                "cannot census source tree",
                current,
                e,
            )
        })?
        .collect::<Result<Vec<_>, _>>()
        .map_err(|e| {
            ProblemariumError::new(
                ErrorCode::Io,
                Stage::Snapshot,
                "cannot enumerate source tree",
                Some(current.to_path_buf()),
            )
            .caused_by(e)
        })?;
    entries.sort_by_key(|entry| os_sort_key(&entry.file_name()));
    for entry in entries {
        let path = entry.path();
        let metadata = fs::symlink_metadata(&path).map_err(|e| {
            io_error(
                ErrorCode::Io,
                Stage::Snapshot,
                "cannot inspect source tree entry",
                &path,
                e,
            )
        })?;
        if metadata.file_type().is_symlink() {
            return Err(ProblemariumError::new(
                ErrorCode::Input,
                Stage::Snapshot,
                "source symlink is not supported",
                Some(path),
            ));
        }
        let relative = path.strip_prefix(root).map_err(|_| {
            ProblemariumError::new(
                ErrorCode::Io,
                Stage::Snapshot,
                "source entry escaped collection root",
                Some(path.clone()),
            )
        })?;
        let relative = relative
            .to_str()
            .ok_or_else(|| {
                ProblemariumError::new(
                    ErrorCode::Encoding,
                    Stage::Snapshot,
                    "source path is not valid UTF-8",
                    Some(path.clone()),
                )
            })?
            .replace('\\', "/");
        let entry_census = census_entry(&path, &metadata)?;
        census.insert(relative, entry_census);
        if metadata.is_dir() {
            collect_tree(root, &path, census)?;
        }
    }
    Ok(())
}

fn census_entry(path: &Path, metadata: &fs::Metadata) -> Result<CensusEntry, ProblemariumError> {
    let kind = if metadata.is_dir() {
        "directory"
    } else if metadata.is_file() {
        "file"
    } else {
        "other"
    };
    if kind == "other" {
        return Err(ProblemariumError::new(
            ErrorCode::Input,
            Stage::Snapshot,
            "source contains an unsupported filesystem entry",
            Some(path.to_path_buf()),
        ));
    }
    let modified = metadata.modified().map_err(|e| {
        io_error(
            ErrorCode::Io,
            Stage::Snapshot,
            "cannot read source modification time",
            path,
            e,
        )
    })?;
    let modified_ns = modified
        .duration_since(UNIX_EPOCH)
        .unwrap_or_default()
        .as_nanos();
    #[cfg(unix)]
    let mode = {
        use std::os::unix::fs::MetadataExt;
        metadata.mode()
    };
    #[cfg(not(unix))]
    let mode = 0;
    let sha256 = if metadata.is_file() {
        hash_file(path)?
    } else {
        String::new()
    };
    #[cfg(unix)]
    let (device, inode) = {
        use std::os::unix::fs::MetadataExt;
        (metadata.dev(), metadata.ino())
    };
    Ok(CensusEntry {
        kind,
        mode,
        size: metadata.len(),
        modified_ns,
        sha256,
        #[cfg(unix)]
        device,
        #[cfg(unix)]
        inode,
    })
}

fn copy_tree_checked(source: &Path, destination: &Directory) -> Result<(), ProblemariumError> {
    let metadata = fs::symlink_metadata(source)
        .map_err(|e| source_changed_error("cannot inspect collection for copy", source, e))?;
    if metadata.file_type().is_symlink() || !metadata.is_dir() {
        return Err(source_changed_error(
            "collection changed to a non-directory or symlink during snapshot copy",
            source,
            std::io::Error::new(
                std::io::ErrorKind::InvalidData,
                "invalid collection entry kind",
            ),
        ));
    }
    let mut entries = fs::read_dir(source)
        .map_err(|e| source_changed_error("cannot enumerate collection for snapshot", source, e))?
        .collect::<Result<Vec<_>, _>>()
        .map_err(|e| source_changed_error("cannot read collection entry", source, e))?;
    entries.sort_by_key(|entry| os_sort_key(&entry.file_name()));
    for entry in entries {
        let from = entry.path();
        let name = entry.file_name();
        let before = fs::symlink_metadata(&from)
            .map_err(|e| source_changed_error("cannot inspect source before copy", &from, e))?;
        if before.file_type().is_symlink() {
            return Err(source_changed_error(
                "source entry became a symlink during snapshot copy",
                &from,
                std::io::Error::new(std::io::ErrorKind::InvalidData, "source symlink"),
            ));
        }
        if before.is_dir() {
            let child = destination
                .create_directory_all(Path::new(&name))
                .map_err(|e| {
                    io_error(
                        ErrorCode::Io,
                        Stage::Snapshot,
                        "cannot create snapshot directory",
                        &destination.display_path().join(&name),
                        e,
                    )
                })?;
            copy_tree_checked(&from, &child)?;
        } else if before.is_file() {
            copy_file_checked_to(&from, destination, Path::new(&name))?;
        } else {
            return Err(source_changed_error(
                "source entry changed to an unsupported kind during snapshot copy",
                &from,
                std::io::Error::new(std::io::ErrorKind::InvalidData, "unsupported source entry"),
            ));
        }
        let after = fs::symlink_metadata(&from)
            .map_err(|e| source_changed_error("cannot inspect source after copy", &from, e))?;
        if !same_entry_identity(&before, &after) {
            return Err(source_changed_error(
                "source entry changed while copying snapshot",
                &from,
                std::io::Error::other("source metadata changed"),
            ));
        }
    }
    destination
        .file()
        .set_permissions(metadata.permissions())
        .map_err(|e| {
            io_error(
                ErrorCode::Io,
                Stage::Snapshot,
                "cannot preserve snapshot directory permissions",
                destination.display_path(),
                e,
            )
        })?;
    Ok(())
}

fn copy_file_checked_to(
    source: &Path,
    destination_root: &Directory,
    destination: &Path,
) -> Result<(), ProblemariumError> {
    let before = fs::symlink_metadata(source)
        .map_err(|e| source_changed_error("cannot inspect source file before copy", source, e))?;
    if before.file_type().is_symlink() || !before.is_file() {
        return Err(source_changed_error(
            "snapshot input changed to a non-file or symlink after census",
            source,
            std::io::Error::new(std::io::ErrorKind::InvalidData, "invalid source file kind"),
        ));
    }
    let bytes = fs::read(source)
        .map_err(|e| source_changed_error("cannot read file for snapshot", source, e))?;
    let after = fs::symlink_metadata(source)
        .map_err(|e| source_changed_error("cannot inspect source file after copy", source, e))?;
    if !same_entry_identity(&before, &after) || before.len() != bytes.len() as u64 {
        return Err(source_changed_error(
            "source file changed while it was copied",
            source,
            std::io::Error::other("source metadata changed"),
        ));
    }
    #[cfg(unix)]
    let mode = {
        use std::os::unix::fs::PermissionsExt;
        (before.permissions().mode() & 0o7777) as u16
    };
    #[cfg(not(unix))]
    let mode = 0o644u16;
    let mut file = destination_root
        .create_file_all(destination, mode)
        .map_err(|e| {
            io_error(
                ErrorCode::Io,
                Stage::Snapshot,
                "cannot create snapshot file exclusively",
                &destination_root.display_path().join(destination),
                e,
            )
        })?;
    file.write_all(&bytes).map_err(|e| {
        io_error(
            ErrorCode::Io,
            Stage::Snapshot,
            "cannot write snapshot file",
            &destination_root.display_path().join(destination),
            e,
        )
    })?;
    file.set_permissions(before.permissions()).map_err(|e| {
        io_error(
            ErrorCode::Io,
            Stage::Snapshot,
            "cannot preserve snapshot permissions",
            &destination_root.display_path().join(destination),
            e,
        )
    })?;
    Ok(())
}

fn same_entry_identity(a: &fs::Metadata, b: &fs::Metadata) -> bool {
    if a.len() != b.len()
        || a.modified().ok() != b.modified().ok()
        || a.file_type().is_symlink() != b.file_type().is_symlink()
    {
        return false;
    }
    #[cfg(unix)]
    {
        use std::os::unix::fs::MetadataExt;
        a.dev() == b.dev() && a.ino() == b.ino() && a.mode() == b.mode()
    }
    #[cfg(not(unix))]
    {
        true
    }
}

fn same_identity(a: &fs::Metadata, b: &fs::Metadata) -> bool {
    #[cfg(unix)]
    {
        use std::os::unix::fs::MetadataExt;
        a.dev() == b.dev() && a.ino() == b.ino()
    }
    #[cfg(not(unix))]
    {
        a.is_dir() && b.is_dir()
    }
}

fn digest_census(census: &Census) -> String {
    let mut hasher = Sha256::new();
    for (path, entry) in census {
        hasher.update(path.as_bytes());
        hasher.update([0]);
        hasher.update(entry.kind.as_bytes());
        hasher.update(entry.mode.to_le_bytes());
        hasher.update(entry.size.to_le_bytes());
        hasher.update(entry.modified_ns.to_le_bytes());
        hasher.update(entry.sha256.as_bytes());
    }
    format!("{:x}", hasher.finalize())
}

fn hash_file(path: &Path) -> Result<String, ProblemariumError> {
    let bytes = fs::read(path).map_err(|e| {
        io_error(
            ErrorCode::Io,
            Stage::Reporting,
            "cannot hash artifact",
            path,
            e,
        )
    })?;
    Ok(format!("{:x}", Sha256::digest(bytes)))
}

fn hash_file_at(
    directory: &Directory,
    path: &Path,
    stage: Stage,
) -> Result<String, ProblemariumError> {
    let bytes = directory.read_file(path).map_err(|error| {
        io_error(
            ErrorCode::Io,
            stage,
            "cannot read file through held output directory",
            &directory.display_path().join(path),
            error,
        )
    })?;
    Ok(format!("{:x}", Sha256::digest(bytes)))
}

fn ensure_below(root: &Path, path: &Path, label: &str) -> Result<(), ProblemariumError> {
    if !path.starts_with(root)
        || path
            .components()
            .any(|component| matches!(component, Component::ParentDir))
    {
        return Err(ProblemariumError::new(
            ErrorCode::Config,
            Stage::Generation,
            format!("{label} escapes output workspace"),
            Some(path.to_path_buf()),
        ));
    }
    Ok(())
}

fn canonical_target(requested: &Path) -> Result<PathBuf, ProblemariumError> {
    let absolute = if requested.is_absolute() {
        requested.to_path_buf()
    } else {
        std::env::current_dir()
            .map_err(|e| {
                ProblemariumError::new(
                    ErrorCode::Io,
                    Stage::Arguments,
                    "cannot resolve current directory",
                    None,
                )
                .caused_by(e)
            })?
            .join(requested)
    };
    let components: Vec<_> = absolute.components().collect();
    let mut result = PathBuf::new();
    for (index, component) in components.iter().enumerate() {
        match component {
            Component::Prefix(_) | Component::RootDir => result.push(component.as_os_str()),
            Component::CurDir => continue,
            Component::ParentDir => {
                result.pop();
            }
            Component::Normal(name) => {
                let candidate = result.join(name);
                match fs::symlink_metadata(&candidate) {
                    Ok(_) => {
                        let more = components[index + 1..]
                            .iter()
                            .any(|part| !matches!(part, Component::CurDir));
                        if !more {
                            return Err(ProblemariumError::new(
                                ErrorCode::OutputExists,
                                Stage::Arguments,
                                "output already exists (including symlink)",
                                Some(candidate),
                            ));
                        }
                        result = fs::canonicalize(&candidate).map_err(|error| {
                            ProblemariumError::new(
                                ErrorCode::Io,
                                Stage::Arguments,
                                "output has a dangling or unresolvable symlink ancestor",
                                Some(candidate.clone()),
                            )
                            .caused_by(error)
                        })?;
                    }
                    Err(error) if error.kind() == std::io::ErrorKind::NotFound => result.push(name),
                    Err(error) => {
                        return Err(io_error(
                            ErrorCode::Io,
                            Stage::Arguments,
                            "cannot inspect output path component",
                            &candidate,
                            error,
                        ));
                    }
                }
            }
        }
    }
    if fs::symlink_metadata(&result).is_ok() {
        return Err(ProblemariumError::new(
            ErrorCode::OutputExists,
            Stage::Arguments,
            "output already exists (including symlink)",
            Some(result),
        ));
    }
    Ok(result)
}

fn validate_output_location(
    output: &Path,
    source_root: &Path,
    config: &Config,
) -> Result<(), ProblemariumError> {
    if !output.starts_with(source_root) {
        return Ok(());
    }
    let relative = output.strip_prefix(source_root).expect("prefix checked");
    let mut components = relative.components();
    let local_root = matches!(components.next(), Some(Component::Normal(name)) if name == "builds");
    if !local_root
        || components.next().is_none()
        || components.any(|part| !matches!(part, Component::Normal(_)))
    {
        return Err(output_location_error(
            "source-tree output must be a new child below source/builds",
            output,
        ));
    }
    let collection =
        resolve_physical_path(&source_root.join(&config.collection().root)).map_err(|error| {
            io_error(
                ErrorCode::Io,
                Stage::Arguments,
                "cannot resolve selected collection for local output safety check",
                source_root,
                error,
            )
        })?;
    let template_root = resolve_physical_path(config.template_root()).map_err(|error| {
        io_error(
            ErrorCode::Io,
            Stage::Arguments,
            "cannot resolve selected template for local output safety check",
            config.template_root(),
            error,
        )
    })?;
    for (label, selected) in [
        ("selected collection", collection),
        ("selected template", template_root),
    ] {
        if paths_overlap(output, &selected) {
            return Err(output_location_error(
                &format!("local output overlaps the {label} input tree"),
                output,
            ));
        }
    }
    Ok(())
}

fn output_location_error(message: &str, output: &Path) -> ProblemariumError {
    ProblemariumError::new(
        ErrorCode::Argument,
        Stage::Arguments,
        message,
        Some(output.to_path_buf()),
    )
}

fn paths_overlap(left: &Path, right: &Path) -> bool {
    left.starts_with(right) || right.starts_with(left)
}

fn resolve_physical_path(path: &Path) -> std::io::Result<PathBuf> {
    let mut result = PathBuf::new();
    for component in path.components() {
        match component {
            Component::RootDir | Component::Prefix(_) => result.push(component.as_os_str()),
            Component::CurDir => continue,
            Component::ParentDir => {
                result.pop();
            }
            Component::Normal(name) => {
                let candidate = result.join(name);
                result = match fs::symlink_metadata(&candidate) {
                    Ok(_) => fs::canonicalize(&candidate)?,
                    Err(error) if error.kind() == std::io::ErrorKind::NotFound => candidate,
                    Err(error) => return Err(error),
                };
            }
        }
    }
    Ok(result)
}

fn utf8_path(path: &Path, label: &str) -> Result<PathBuf, ProblemariumError> {
    if path.to_str().is_none() {
        #[cfg(unix)]
        use std::os::unix::ffi::OsStrExt;
        #[cfg(unix)]
        let bytes = path
            .as_os_str()
            .as_bytes()
            .iter()
            .map(|byte| format!("{byte:02x}"))
            .collect::<String>();
        #[cfg(not(unix))]
        let bytes = path
            .to_string_lossy()
            .as_bytes()
            .iter()
            .map(|byte| format!("{byte:02x}"))
            .collect::<String>();
        return Err(ProblemariumError::new(
            ErrorCode::Encoding,
            Stage::Arguments,
            format!("{label} path is not valid UTF-8 (bytes {bytes})"),
            Some(path.to_path_buf()),
        ));
    }
    Ok(path.to_path_buf())
}

#[cfg(unix)]
fn os_sort_key(value: &std::ffi::OsStr) -> Vec<u8> {
    use std::os::unix::ffi::OsStrExt;
    value.as_bytes().to_vec()
}

#[cfg(test)]
mod descriptor_publication_tests {
    use super::verify_published_entry;
    use crate::directory::Directory;
    use std::ffi::OsStr;
    use std::path::Path;

    #[test]
    fn destination_must_open_as_the_same_real_directory() {
        let temp = tempfile::tempdir().expect("temporary directory");
        let physical = temp.path().canonicalize().expect("physical temp path");
        let parent = Directory::open_or_create_absolute(&physical).expect("held parent");
        let held = parent
            .create_directory_all(Path::new("held-stage"))
            .expect("create held stage");
        verify_published_entry(&parent, OsStr::new("held-stage"), &held)
            .expect("matching destination is accepted");

        assert!(verify_published_entry(&parent, OsStr::new("missing"), &held).is_err());
        std::os::unix::fs::symlink(temp.path(), physical.join("symlink")).expect("create symlink");
        assert!(verify_published_entry(&parent, OsStr::new("symlink"), &held).is_err());

        std::fs::create_dir(physical.join("replacement")).expect("create replacement directory");
        assert!(verify_published_entry(&parent, OsStr::new("replacement"), &held).is_err());
    }
}
#[cfg(not(unix))]
fn os_sort_key(value: &std::ffi::OsStr) -> Vec<u8> {
    value.to_string_lossy().as_bytes().to_vec()
}
