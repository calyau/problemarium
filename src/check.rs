#![forbid(unsafe_code)]

use crate::collection::Inventory;
use crate::config::Config;
use crate::directory::Directory;
use crate::discovery::read_cp1252_at;
use crate::error::{BuildCounts, ErrorCode, ProblemariumError, Stage, io_error};
use crate::output::{Cancellation, census};
use crate::render::{readiness_query, resolve_executable, validate_executable};
use crate::{discover, validate};
use std::fs::File;
use std::path::{Path, PathBuf};

const PACKAGES: [&str; 7] = [
    "geometry", "graphicx", "amssymb", "verbatim", "float", "amsmath", "hyperref",
];

#[derive(Debug, Clone)]
pub struct CheckResult {
    /// Selected configuration key, such as `main`; not the source identity namespace.
    pub collection: String,
    /// Source checkout inspected by the readiness check.
    pub source_root: PathBuf,
    /// Validated topic, problem, and selected attachment counts.
    pub counts: BuildCounts,
    /// Resolved selected TeX engine path, retaining the executable basename.
    pub pdflatex: PathBuf,
    /// First nonempty line returned by the selected TeX engine's version query.
    pub tex_version: String,
    /// Verified `.sty` filenames in the check's fixed package order.
    pub packages: Vec<String>,
}

/// Validate a selected collection and verify its external TeX readiness.
///
/// The operation reads the selected source and templates, runs the selected
/// `pdflatex --version`, and queries the adjacent `kpsewhich` for required
/// packages. It does not render a PDF or create a snapshot, log, or output
/// workspace. The result identifies the selected configuration key and owns
/// the counts and tool/package observations.
///
/// # Errors
///
/// Returns a source/configuration diagnostic for malformed or unreadable
/// inputs, `E_ENCODING` for unsupported selected text/path conversions,
/// `E_SOURCE_CHANGED` when the selected census changes during the probes,
/// `E_RENDER` or `E_IO` for failed external queries, or `E_CANCELLED` when
/// cancellation is requested. Query children are stopped and reaped on every
/// returned failure.
pub fn check(config: &Config, cancel: &Cancellation) -> Result<CheckResult, ProblemariumError> {
    if let Some(signal) = cancel.signal() {
        return Err(cancelled(signal));
    }
    let inventory = validate(discover(config)?)?.into_inner();
    let counts = counts(&inventory);
    check_after_discovery(config, &inventory, cancel, counts)
        .map_err(|error| error.with_counts(counts))
}

fn check_after_discovery(
    config: &Config,
    inventory: &Inventory,
    cancel: &Cancellation,
    counts: BuildCounts,
) -> Result<CheckResult, ProblemariumError> {
    let templates = [
        inventory.header_path.clone(),
        inventory.placeholder_path.clone(),
    ];
    let before = census(&inventory.collection_root, &templates)?;
    read_cp1252_at(&inventory.header_path, config.source_root(), None)?;
    let pdflatex = resolve_executable(&config.render().pdflatex)?;
    if pdflatex.to_str().is_none() {
        return Err(ProblemariumError::new(
            ErrorCode::Encoding,
            Stage::Rendering,
            "resolved pdflatex path is not valid UTF-8",
            Some(pdflatex),
        ));
    }
    let root_file = File::open("/").map_err(|error| {
        io_error(
            ErrorCode::Io,
            Stage::Rendering,
            "cannot open read-only readiness working directory",
            Path::new("/"),
            error,
        )
    })?;
    let root = Directory::from_file(root_file, PathBuf::from("/"));
    let version_output = readiness_query(
        &pdflatex,
        &["--version"],
        &root,
        "pdflatex --version",
        cancel,
    )?;
    let tex_version = version_output
        .lines()
        .find(|line| !line.trim().is_empty())
        .map(str::trim)
        .unwrap_or_default()
        .to_owned();
    let parent = pdflatex.parent().unwrap_or_else(|| Path::new("/"));
    let kpsewhich = validate_executable(parent.join("kpsewhich")).map_err(|mut error| {
        error.message = format!(
            "cannot locate kpsewhich beside selected pdflatex: {}",
            error.message
        );
        error
    })?;
    let mut packages = Vec::with_capacity(PACKAGES.len());
    for package in PACKAGES {
        let label = format!("kpsewhich {package}.sty");
        let _location = readiness_query(
            &kpsewhich,
            &[&format!("{package}.sty")],
            &root,
            &label,
            cancel,
        )?;
        packages.push(format!("{package}.sty"));
    }
    let after = census(&inventory.collection_root, &templates).map_err(|cause| {
        ProblemariumError::new(
            ErrorCode::SourceChanged,
            Stage::Snapshot,
            format!(
                "selected source changed or became unreadable during readiness probes: {}",
                cause.message
            ),
            cause.path.as_deref().cloned(),
        )
        .caused_by(cause)
    })?;
    if before != after {
        return Err(ProblemariumError::new(
            ErrorCode::SourceChanged,
            Stage::Snapshot,
            "selected source changed during readiness probes",
            Some(inventory.collection_root.clone()),
        ));
    }
    if let Some(signal) = cancel.signal() {
        return Err(cancelled(signal));
    }
    Ok(CheckResult {
        collection: config.collection_name().to_owned(),
        source_root: config.source_root().to_path_buf(),
        counts,
        pdflatex,
        tex_version,
        packages,
    })
}

fn counts(inventory: &Inventory) -> BuildCounts {
    let mut problems = 0;
    let mut attachments = 0;
    for problem in inventory.problems() {
        problems += 1;
        attachments +=
            problem.problem_scripts.len() + problem.solution_scripts.len() + problem.movies.len();
    }
    BuildCounts {
        topics: inventory.topics.len(),
        problems,
        attachments,
    }
}

fn cancelled(signal: i32) -> ProblemariumError {
    ProblemariumError::new(
        ErrorCode::Cancelled,
        Stage::Rendering,
        format!("readiness check cancelled by signal {signal}"),
        None,
    )
    .with_signal(signal)
}
