use serde::Serialize;
use std::error::Error as StdError;
use std::path::PathBuf;

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize)]
pub enum ErrorCode {
    #[serde(rename = "E_ARGUMENT")]
    Argument,
    #[serde(rename = "E_CONFIG")]
    Config,
    #[serde(rename = "E_INPUT")]
    Input,
    #[serde(rename = "E_SOURCE_CHANGED")]
    SourceChanged,
    #[serde(rename = "E_RENDER")]
    Render,
    #[serde(rename = "E_OUTPUT_EXISTS")]
    OutputExists,
    #[serde(rename = "E_PUBLICATION_UNSUPPORTED")]
    PublicationUnsupported,
    #[serde(rename = "E_CANCELLED")]
    Cancelled,
    #[serde(rename = "E_IO")]
    Io,
    #[serde(rename = "E_LOGGING")]
    Logging,
    #[serde(rename = "E_ENCODING")]
    Encoding,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize)]
#[serde(rename_all = "snake_case")]
pub enum Stage {
    Arguments,
    Configuration,
    Discovery,
    Snapshot,
    Generation,
    Rendering,
    Publication,
    Reporting,
}

#[derive(Debug, Clone, Copy, Serialize)]
pub struct BuildCounts {
    pub topics: usize,
    pub problems: usize,
    pub attachments: usize,
}

#[derive(Debug, thiserror::Error)]
#[error("{message}")]
pub struct ProblemariumError {
    pub code: ErrorCode,
    pub stage: Stage,
    pub message: String,
    pub path: Option<Box<PathBuf>>,
    pub retained_stage: Option<Box<PathBuf>>,
    pub counts: Option<Box<BuildCounts>>,
    pub signal: Option<i32>,
    #[source]
    pub source: Option<Box<dyn StdError + Send + Sync>>,
}

impl ProblemariumError {
    pub fn new(
        code: ErrorCode,
        stage: Stage,
        message: impl Into<String>,
        path: Option<PathBuf>,
    ) -> Self {
        Self {
            code,
            stage,
            message: message.into(),
            path: path.map(Box::new),
            retained_stage: None,
            counts: None,
            signal: None,
            source: None,
        }
    }

    pub fn caused_by<E>(mut self, source: E) -> Self
    where
        E: StdError + Send + Sync + 'static,
    {
        self.source = Some(Box::new(source));
        self
    }

    pub fn retain_stage(mut self, path: PathBuf) -> Self {
        self.retained_stage = Some(Box::new(path));
        self
    }

    pub fn with_counts(mut self, counts: BuildCounts) -> Self {
        self.counts = Some(Box::new(counts));
        self
    }
    pub fn with_signal(mut self, signal: i32) -> Self {
        self.signal = Some(signal);
        self
    }

    pub fn cause_text(&self) -> Option<String> {
        self.source.as_ref().map(ToString::to_string)
    }
}

pub(crate) fn io_error(
    code: ErrorCode,
    stage: Stage,
    action: &str,
    path: &std::path::Path,
    source: std::io::Error,
) -> ProblemariumError {
    ProblemariumError::new(
        code,
        stage,
        format!("{action}: {source}"),
        Some(path.to_path_buf()),
    )
    .caused_by(source)
}
