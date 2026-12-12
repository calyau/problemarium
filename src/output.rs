use crate::collection::{Attachment, Inventory};
use crate::config::Config;
use crate::discovery::{attachment_records, discover};
use crate::error::{BuildCounts, ErrorCode, ProblemariumError, Stage, io_error};
use crate::latex::{normalize_geometry, write_driver, write_inventory};
use crate::render::{TeXInfo, render};
use crate::validation::validate;
use serde::Serialize;
use serde_json::json;
use sha2::{Digest, Sha256};
use std::collections::BTreeMap;
use std::fs::{self, File};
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
struct CensusEntry {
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

type Census = BTreeMap<String, CensusEntry>;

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
    if final_output.starts_with(&source_root) {
        return Err(ProblemariumError::new(
            ErrorCode::Argument,
            Stage::Arguments,
            "output must be outside the source tree",
            Some(final_output),
        ));
    }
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
    fs::create_dir_all(&parent).map_err(|e| {
        io_error(
            ErrorCode::Io,
            Stage::Snapshot,
            "cannot create output parent",
            &parent,
            e,
        )
    })?;
    let canonical_parent = fs::canonicalize(&parent).map_err(|e| {
        io_error(
            ErrorCode::Io,
            Stage::Snapshot,
            "cannot resolve output parent",
            &parent,
            e,
        )
    })?;
    if canonical_parent != parent {
        return Err(ProblemariumError::new(
            ErrorCode::Io,
            Stage::Snapshot,
            "output parent changed while it was being prepared",
            Some(parent),
        ));
    }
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
    let parent_handle = File::open(&canonical_parent).map_err(|e| {
        io_error(
            ErrorCode::Io,
            Stage::Snapshot,
            "cannot open output parent directory",
            &canonical_parent,
            e,
        )
    })?;
    let initial_parent_metadata = parent_handle.metadata().map_err(|e| {
        io_error(
            ErrorCode::Io,
            Stage::Snapshot,
            "cannot inspect output parent handle",
            &canonical_parent,
            e,
        )
    })?;
    let temp = Builder::new()
        .prefix(".problemarium-build-")
        .tempdir_in(&canonical_parent)
        .map_err(|e| {
            io_error(
                ErrorCode::Io,
                Stage::Snapshot,
                "cannot create private sibling staging directory",
                &canonical_parent,
                e,
            )
        })?;
    let stage = temp.keep();
    let stage_name = stage
        .file_name()
        .ok_or_else(|| {
            ProblemariumError::new(
                ErrorCode::Io,
                Stage::Snapshot,
                "staging directory has no basename",
                Some(stage.clone()),
            )
        })?
        .to_os_string();
    let result = build_in_stage(
        &request.config,
        &stage,
        &final_output,
        request.generate_only,
        cancel,
    );
    let result = match result {
        Ok(result) => result,
        Err(error) => return Err(error.retain_stage(stage)),
    };
    let counts = BuildCounts {
        topics: result.topics,
        problems: result.problems,
        attachments: result.attachments,
    };
    if let Some(signal) = cancel.signal() {
        return Err(ProblemariumError::new(
            ErrorCode::Cancelled,
            Stage::Publication,
            format!("build cancelled by signal {signal}"),
            Some(final_output),
        )
        .with_signal(signal)
        .with_counts(counts)
        .retain_stage(stage));
    }
    let current_parent_metadata = fs::metadata(&canonical_parent).map_err(|e| {
        io_error(
            ErrorCode::Io,
            Stage::Publication,
            "cannot recheck output parent",
            &canonical_parent,
            e,
        )
        .with_counts(counts)
        .retain_stage(stage.clone())
    })?;
    if !same_identity(&initial_parent_metadata, &current_parent_metadata) {
        return Err(ProblemariumError::new(
            ErrorCode::Io,
            Stage::Publication,
            "output parent identity changed during build",
            Some(canonical_parent),
        )
        .with_counts(counts)
        .retain_stage(stage));
    }
    let final_name = output_name;
    match rustix::fs::renameat_with(
        &parent_handle,
        &stage_name,
        &parent_handle,
        &final_name,
        rustix::fs::RenameFlags::NOREPLACE,
    ) {
        Ok(()) => Ok(BuildResult {
            output: final_output,
            ..result
        }),
        Err(error) if error == rustix::io::Errno::EXIST || error == rustix::io::Errno::NOTEMPTY => {
            Err(ProblemariumError::new(
                ErrorCode::OutputExists,
                Stage::Publication,
                "another process created the output destination before publication",
                Some(final_output),
            )
            .with_counts(counts)
            .retain_stage(stage))
        }
        Err(error)
            if error == rustix::io::Errno::NOSYS
                || error == rustix::io::Errno::OPNOTSUPP
                || error == rustix::io::Errno::INVAL =>
        {
            Err(ProblemariumError::new(
                ErrorCode::PublicationUnsupported,
                Stage::Publication,
                format!(
                    "filesystem does not support atomic no-replace directory publication: {error}"
                ),
                Some(final_output),
            )
            .caused_by(error)
            .with_counts(counts)
            .retain_stage(stage))
        }
        Err(error) => Err(ProblemariumError::new(
            ErrorCode::Io,
            Stage::Publication,
            format!("cannot publish completed output: {error}"),
            Some(final_output),
        )
        .caused_by(error)
        .with_counts(counts)
        .retain_stage(stage)),
    }
}

fn build_in_stage(
    config: &Config,
    stage: &Path,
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
    stage: &Path,
    output: &Path,
    generate_only: bool,
    cancel: &Cancellation,
    original_inventory: Inventory,
) -> Result<BuildResult, ProblemariumError> {
    let template_files = [
        original_inventory.header_path.clone(),
        original_inventory.placeholder_path.clone(),
    ];
    let before = census(&original_inventory.collection_root, &template_files)?;
    let collection_relative = Path::new(&config.output().snapshot_root);
    let snapshot_collection = stage.join(collection_relative);
    copy_tree_checked(&original_inventory.collection_root, &snapshot_collection)?;
    let book = stage.join(&config.output().book_dir);
    fs::create_dir_all(&book).map_err(|e| {
        io_error(
            ErrorCode::Io,
            Stage::Snapshot,
            "cannot create output book directory",
            &book,
            e,
        )
    })?;
    let header_destination = book.join(&config.collection().header);
    let placeholder_destination = book.join(&config.collection().placeholder);
    copy_file_checked(&original_inventory.header_path, &header_destination)?;
    copy_file_checked(
        &original_inventory.placeholder_path,
        &placeholder_destination,
    )?;
    let after_copy = census(&original_inventory.collection_root, &template_files)?;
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
    let snapshot_config = config.for_snapshot(stage.to_path_buf(), book.clone());
    let inventory = validate(discover(&snapshot_config)?)?.into_inner();
    let snapshot_digest = digest_census(&before);
    let attachments = attachment_records(&inventory, stage, &config.output().downloads)?;
    copy_attachments(&inventory, &attachments, stage)?;
    let driver = stage.join(&config.output().driver);
    ensure_below(stage, &driver, "driver path")?;
    if let Some(parent) = driver.parent() {
        fs::create_dir_all(parent).map_err(|e| {
            io_error(
                ErrorCode::Io,
                Stage::Generation,
                "cannot create driver directory",
                parent,
                e,
            )
        })?;
    }
    write_driver(&inventory, &driver)?;
    let inventory_path = stage.join(&config.output().inventory);
    ensure_below(stage, &inventory_path, "inventory path")?;
    write_inventory(&inventory, &attachments, &inventory_path, &snapshot_digest)?;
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
        tex_info = Some(render(config, &book, driver_name, cancel)?);
        let pdf = stage.join(&config.output().pdf);
        ensure_below(stage, &pdf, "PDF path")?;
        let metadata = fs::metadata(&pdf).map_err(|e| {
            io_error(
                ErrorCode::Render,
                Stage::Rendering,
                "pdflatex exited successfully but PDF is missing",
                &pdf,
                e,
            )
        })?;
        if metadata.len() == 0 {
            return Err(ProblemariumError::new(
                ErrorCode::Render,
                Stage::Rendering,
                "pdflatex exited successfully but PDF is empty",
                Some(pdf),
            ));
        }
        let geometry = stage.join(&config.output().geometry);
        ensure_below(stage, &geometry, "geometry path")?;
        normalize_geometry(&book, &geometry)?;
        rendered = true;
    }
    let after_render = census(&original_inventory.collection_root, &template_files)?;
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
    stage: &Path,
) -> Result<(), ProblemariumError> {
    for attachment in attachments {
        let source = inventory.source_root.join(&attachment.source);
        let destination = stage.join(&attachment.destination);
        ensure_below(stage, &destination, "attachment destination")?;
        if let Some(parent) = destination.parent() {
            fs::create_dir_all(parent).map_err(|e| {
                io_error(
                    ErrorCode::Io,
                    Stage::Generation,
                    "cannot create attachment directory",
                    parent,
                    e,
                )
            })?;
        }
        copy_file_checked(&source, &destination)?;
        let digest = hash_file(&destination)?;
        if digest != attachment.sha256 {
            return Err(ProblemariumError::new(
                ErrorCode::SourceChanged,
                Stage::Generation,
                "attachment bytes changed between inventory and export",
                Some(source),
            ));
        }
    }
    Ok(())
}

fn enumerate_artifacts(
    stage: &Path,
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

fn artifact(stage: &Path, role: &str, path: &Path) -> Result<Artifact, ProblemariumError> {
    let absolute = stage.join(path);
    let relative = absolute.strip_prefix(stage).map_err(|_| {
        ProblemariumError::new(
            ErrorCode::Io,
            Stage::Reporting,
            "artifact escaped output workspace",
            Some(absolute.clone()),
        )
    })?;
    let relative = relative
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
        sha256: hash_file(&absolute)?,
    })
}

fn write_build_record(
    stage: &Path,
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
    let path = stage.join("build-record.json");
    let bytes = serde_json::to_vec_pretty(&record).map_err(|e| {
        ProblemariumError::new(
            ErrorCode::Io,
            Stage::Reporting,
            "cannot serialize build record",
            Some(path.clone()),
        )
        .caused_by(e)
    })?;
    fs::write(&path, bytes).map_err(|e| {
        io_error(
            ErrorCode::Io,
            Stage::Reporting,
            "cannot write build record",
            &path,
            e,
        )
    })
}

fn census(collection: &Path, templates: &[PathBuf]) -> Result<Census, ProblemariumError> {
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

fn copy_tree_checked(source: &Path, destination: &Path) -> Result<(), ProblemariumError> {
    let metadata = fs::symlink_metadata(source).map_err(|e| {
        io_error(
            ErrorCode::Io,
            Stage::Snapshot,
            "cannot inspect collection for copy",
            source,
            e,
        )
    })?;
    if metadata.file_type().is_symlink() || !metadata.is_dir() {
        return Err(ProblemariumError::new(
            ErrorCode::Input,
            Stage::Snapshot,
            "collection must be a real directory",
            Some(source.to_path_buf()),
        ));
    }
    fs::create_dir_all(destination).map_err(|e| {
        io_error(
            ErrorCode::Io,
            Stage::Snapshot,
            "cannot create snapshot directory",
            destination,
            e,
        )
    })?;
    let mut entries = fs::read_dir(source)
        .map_err(|e| {
            io_error(
                ErrorCode::Io,
                Stage::Snapshot,
                "cannot enumerate collection for snapshot",
                source,
                e,
            )
        })?
        .collect::<Result<Vec<_>, _>>()
        .map_err(|e| {
            ProblemariumError::new(
                ErrorCode::Io,
                Stage::Snapshot,
                "cannot read collection entry",
                Some(source.to_path_buf()),
            )
            .caused_by(e)
        })?;
    entries.sort_by_key(|entry| os_sort_key(&entry.file_name()));
    for entry in entries {
        let from = entry.path();
        let to = destination.join(entry.file_name());
        let before = fs::symlink_metadata(&from).map_err(|e| {
            io_error(
                ErrorCode::Io,
                Stage::Snapshot,
                "cannot inspect source before copy",
                &from,
                e,
            )
        })?;
        if before.file_type().is_symlink() {
            return Err(ProblemariumError::new(
                ErrorCode::Input,
                Stage::Snapshot,
                "source symlink is not supported",
                Some(from),
            ));
        }
        if before.is_dir() {
            copy_tree_checked(&from, &to)?;
        } else if before.is_file() {
            copy_file_checked(&from, &to)?;
        } else {
            return Err(ProblemariumError::new(
                ErrorCode::Input,
                Stage::Snapshot,
                "unsupported source file kind",
                Some(from),
            ));
        }
        let after = fs::symlink_metadata(&from).map_err(|e| {
            io_error(
                ErrorCode::Io,
                Stage::Snapshot,
                "cannot inspect source after copy",
                &from,
                e,
            )
        })?;
        if !same_entry_identity(&before, &after) {
            return Err(ProblemariumError::new(
                ErrorCode::SourceChanged,
                Stage::Snapshot,
                "source entry changed while copying snapshot",
                Some(from),
            ));
        }
    }
    fs::set_permissions(destination, metadata.permissions()).map_err(|e| {
        io_error(
            ErrorCode::Io,
            Stage::Snapshot,
            "cannot preserve snapshot directory permissions",
            destination,
            e,
        )
    })?;
    Ok(())
}

fn copy_file_checked(source: &Path, destination: &Path) -> Result<(), ProblemariumError> {
    let before = fs::symlink_metadata(source).map_err(|e| {
        io_error(
            ErrorCode::Io,
            Stage::Snapshot,
            "cannot inspect source file before copy",
            source,
            e,
        )
    })?;
    if before.file_type().is_symlink() || !before.is_file() {
        return Err(ProblemariumError::new(
            ErrorCode::Input,
            Stage::Snapshot,
            "snapshot input must be a regular non-symlink file",
            Some(source.to_path_buf()),
        ));
    }
    let bytes = fs::read(source).map_err(|e| {
        io_error(
            ErrorCode::Io,
            Stage::Snapshot,
            "cannot read file for snapshot",
            source,
            e,
        )
    })?;
    let after = fs::symlink_metadata(source).map_err(|e| {
        io_error(
            ErrorCode::Io,
            Stage::Snapshot,
            "cannot inspect source file after read",
            source,
            e,
        )
    })?;
    if !same_entry_identity(&before, &after)
        || format!("{:x}", Sha256::digest(&bytes)) != hash_file(source)?
    {
        return Err(ProblemariumError::new(
            ErrorCode::SourceChanged,
            Stage::Snapshot,
            "source file changed while it was copied",
            Some(source.to_path_buf()),
        ));
    }
    if let Some(parent) = destination.parent() {
        fs::create_dir_all(parent).map_err(|e| {
            io_error(
                ErrorCode::Io,
                Stage::Snapshot,
                "cannot create snapshot parent",
                parent,
                e,
            )
        })?;
    }
    fs::write(destination, &bytes).map_err(|e| {
        io_error(
            ErrorCode::Io,
            Stage::Snapshot,
            "cannot write snapshot file",
            destination,
            e,
        )
    })?;
    fs::set_permissions(destination, before.permissions()).map_err(|e| {
        io_error(
            ErrorCode::Io,
            Stage::Snapshot,
            "cannot preserve snapshot permissions",
            destination,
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
#[cfg(not(unix))]
fn os_sort_key(value: &std::ffi::OsStr) -> Vec<u8> {
    value.to_string_lossy().as_bytes().to_vec()
}
