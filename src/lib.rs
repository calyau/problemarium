//! Reusable, read-only Problemarium inventory and PDF build operations.

#![deny(unsafe_code)]
#![deny(unsafe_op_in_unsafe_fn)]
#![deny(clippy::undocumented_unsafe_blocks)]

mod check;
#[forbid(unsafe_code)]
mod collection;
#[forbid(unsafe_code)]
mod config;
#[forbid(unsafe_code)]
mod directory;
#[forbid(unsafe_code)]
mod discovery;
#[forbid(unsafe_code)]
mod error;
#[forbid(unsafe_code)]
mod latex;
#[forbid(unsafe_code)]
mod output;
#[forbid(unsafe_code)]
mod render;
mod spawn;
#[forbid(unsafe_code)]
mod validation;

pub use check::{CheckResult, check};
pub use collection::{AttachmentRole, Inventory, ProblemId, SolutionState, ValidatedInventory};
pub use config::{Config, ConfigOverrides, ConfigRequest};
pub use error::{BuildCounts, ErrorCode, ProblemariumError, Stage};
pub use output::{Artifact, BuildRequest, BuildResult, Cancellation};

use std::path::Path;

/// Load, merge, and validate one effective configuration.
///
/// # Errors
///
/// Returns a contextual error when a configuration source is missing, malformed,
/// has an unknown field, or resolves to an unsupported path or mode.
pub fn load_config(request: &ConfigRequest) -> Result<Config, ProblemariumError> {
    config::load(request)
}

/// Discover an owned inventory without invoking TeX.
///
/// # Errors
///
/// Returns an input error for malformed, missing, ambiguous, unreadable, or
/// symlinked selected source entries.
pub fn discover(config: &Config) -> Result<Inventory, ProblemariumError> {
    discovery::discover(config)
}

/// Validate a discovered inventory and its references.
///
/// # Errors
///
/// Returns an input error when selected source records or references are invalid.
pub fn validate(inventory: Inventory) -> Result<ValidatedInventory, ProblemariumError> {
    validation::validate(inventory)
}

/// Build a private snapshot and publish its completed artifacts.
///
/// # Errors
///
/// Returns a stage-specific error while preserving the original source and any
/// competing destination. Failed staging is retained for diagnosis.
pub fn build(
    request: &BuildRequest,
    cancel: &Cancellation,
) -> Result<BuildResult, ProblemariumError> {
    output::build(request, cancel)
}

pub(crate) fn path_from_config(
    root: &Path,
    value: &str,
) -> Result<std::path::PathBuf, ProblemariumError> {
    let path = Path::new(value);
    if path.is_absolute()
        || path
            .components()
            .any(|part| matches!(part, std::path::Component::ParentDir))
    {
        return Err(ProblemariumError::new(
            ErrorCode::Config,
            Stage::Configuration,
            format!("configured path must stay below its declared root: {value}"),
            Some(root.join(value)),
        ));
    }
    Ok(root.join(path))
}
