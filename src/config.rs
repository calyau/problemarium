use crate::error::{ErrorCode, ProblemariumError, Stage};
use confyg::Confygery;
use regex::Regex;
use serde::Deserialize;
use std::collections::BTreeMap;
use std::env;
use std::ffi::OsStr;
use std::fs;
use std::path::{Component, Path, PathBuf};
use toml::{Table, Value};

const EMBEDDED_DEFAULT: &str = include_str!("../config/default.toml");
const EMBEDDED_STAGED: &str = include_str!("../config/staged.toml");
const ENV_PREFIX: &str = "PROBLEMARIUM_";
const SUPPORTED_ENV: [&str; 4] = [
    "PROBLEMARIUM_RENDER_PDFLATEX",
    "PROBLEMARIUM_RENDER_PASSES",
    "PROBLEMARIUM_LOGGING_LEVEL",
    "PROBLEMARIUM_LOGGING_COLOURED",
];

#[derive(Debug, Clone)]
pub struct ConfigRequest {
    pub source_root: PathBuf,
    pub working_directory: PathBuf,
    pub explicit_config: Option<PathBuf>,
    pub collection: String,
    pub overrides: ConfigOverrides,
}

impl ConfigRequest {
    pub fn new(source_root: PathBuf, working_directory: PathBuf) -> Self {
        Self {
            source_root,
            working_directory,
            explicit_config: None,
            collection: "main".to_owned(),
            overrides: ConfigOverrides::default(),
        }
    }
}

#[derive(Debug, Clone, Default)]
pub struct ConfigOverrides {
    pub pdflatex: Option<String>,
}

#[derive(Debug, Clone, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Config {
    schema_version: u32,
    collections: BTreeMap<String, CollectionConfig>,
    render: RenderConfig,
    output: OutputConfig,
    logging: LoggingConfig,
    #[serde(skip)]
    source_root: PathBuf,
    #[serde(skip)]
    collection_name: String,
    #[serde(skip)]
    template_root: PathBuf,
    #[serde(skip)]
    compiled_directory_pattern: Option<Regex>,
    #[serde(skip)]
    compiled_exclude_directory: Option<Regex>,
    #[serde(skip)]
    compiled_exclude_attachment: Option<Regex>,
    #[serde(skip)]
    compiled_solution_script: Option<Regex>,
    #[serde(skip)]
    primary_template_parts: Vec<TemplatePart>,
    #[serde(skip)]
    solution_template_parts: Vec<TemplatePart>,
    #[serde(skip)]
    download_template_parts: Vec<TemplatePart>,
}

#[derive(Debug, Clone, Deserialize)]
#[serde(deny_unknown_fields)]
pub(crate) struct CollectionConfig {
    pub enabled: bool,
    #[serde(default = "default_true")]
    pub validate_order_identifiers: bool,
    pub root: String,
    pub identity_namespace: String,
    pub directory_pattern: String,
    pub exclude_directory_pattern: String,
    pub primary_template: String,
    pub solution_template: String,
    pub encoding: String,
    pub script_extensions: Vec<String>,
    pub movie_extensions: Vec<String>,
    pub exclude_attachment_pattern: String,
    pub solution_script_pattern: String,
    pub template_dirs: Vec<String>,
    pub header: String,
    pub placeholder: String,
    pub topic_display: TopicDisplay,
}

fn default_true() -> bool {
    true
}

#[derive(Debug, Clone, Deserialize)]
#[serde(deny_unknown_fields)]
pub(crate) struct TopicDisplay {
    pub remove_order_prefix: bool,
    pub hyphens_to_spaces: bool,
}

#[derive(Debug, Clone, Deserialize)]
#[serde(deny_unknown_fields)]
pub(crate) struct RenderConfig {
    pub pdflatex: String,
    pub passes: usize,
}

#[derive(Debug, Clone, Deserialize, serde::Serialize)]
#[serde(deny_unknown_fields)]
pub(crate) struct OutputConfig {
    pub book_dir: String,
    pub driver: String,
    pub pdf: String,
    pub inventory: String,
    pub downloads: String,
    pub geometry: String,
    pub snapshot_root: String,
}

#[derive(Debug, Clone, Deserialize)]
#[serde(deny_unknown_fields)]
pub(crate) struct LoggingConfig {
    pub level: String,
    pub coloured: bool,
}

#[derive(Debug, Clone)]
pub(crate) enum TemplatePart {
    Literal(String),
    Capture(String),
}

impl Config {
    pub fn source_root(&self) -> &Path {
        &self.source_root
    }
    pub fn collection_name(&self) -> &str {
        &self.collection_name
    }
    pub(crate) fn collection(&self) -> &CollectionConfig {
        &self.collections[&self.collection_name]
    }
    pub(crate) fn render(&self) -> &RenderConfig {
        &self.render
    }
    pub(crate) fn output(&self) -> &OutputConfig {
        &self.output
    }
    pub fn logging_level(&self) -> &str {
        &self.logging.level
    }
    pub fn logging_coloured(&self) -> bool {
        self.logging.coloured
    }
    pub fn template_root(&self) -> &Path {
        &self.template_root
    }
    pub(crate) fn directory_regex(&self) -> &Regex {
        self.compiled_directory_pattern
            .as_ref()
            .expect("validated config")
    }
    pub(crate) fn exclude_directory_regex(&self) -> &Regex {
        self.compiled_exclude_directory
            .as_ref()
            .expect("validated config")
    }
    pub(crate) fn exclude_attachment_regex(&self) -> &Regex {
        self.compiled_exclude_attachment
            .as_ref()
            .expect("validated config")
    }
    pub(crate) fn solution_script_regex(&self) -> &Regex {
        self.compiled_solution_script
            .as_ref()
            .expect("validated config")
    }
    pub(crate) fn primary_template_parts(&self) -> &[TemplatePart] {
        &self.primary_template_parts
    }
    pub(crate) fn solution_template_parts(&self) -> &[TemplatePart] {
        &self.solution_template_parts
    }
    pub(crate) fn download_template_parts(&self) -> &[TemplatePart] {
        &self.download_template_parts
    }

    pub(crate) fn for_snapshot(&self, source_root: PathBuf, template_root: PathBuf) -> Self {
        let mut snapshot = self.clone();
        snapshot.source_root = source_root;
        snapshot.template_root = template_root;
        snapshot
            .collections
            .get_mut(&snapshot.collection_name)
            .expect("selected collection was validated")
            .root = snapshot.output.snapshot_root.clone();
        snapshot
    }
}

pub(crate) fn load(request: &ConfigRequest) -> Result<Config, ProblemariumError> {
    let source_root = utf8_path(&request.source_root, "source-root")?;
    let working_directory = utf8_path(&request.working_directory, "working directory")?;
    let source_root = fs::canonicalize(&source_root).map_err(|e| {
        ProblemariumError::new(
            ErrorCode::Config,
            Stage::Configuration,
            "source root does not exist or cannot be resolved",
            Some(source_root.clone()),
        )
        .caused_by(e)
    })?;
    if !source_root.is_dir() {
        return Err(ProblemariumError::new(
            ErrorCode::Config,
            Stage::Configuration,
            "source root is not a directory",
            Some(source_root),
        ));
    }

    let mut merged = layer_from_str(EMBEDDED_DEFAULT, "embedded default")?;
    if request.collection == "staged" {
        let staged = layer_from_str(EMBEDDED_STAGED, "embedded staged profile")?;
        overlay(&mut merged, &staged);
    }
    let optional_file = source_root.join("problemarium.toml");
    if optional_file.exists() {
        overlay(&mut merged, &layer_from_file(&optional_file, true)?);
    }
    if let Some(path) = &request.explicit_config {
        let resolved = if path.is_absolute() {
            path.clone()
        } else {
            working_directory.join(path)
        };
        let resolved = utf8_path(&resolved, "explicit config path")?;
        overlay(&mut merged, &layer_from_file(&resolved, false)?);
    }
    let env_layer = environment_layer()?;
    overlay(&mut merged, &env_layer);

    let mut cli = Table::new();
    if let Some(pdflatex) = &request.overrides.pdflatex {
        let mut render = Table::new();
        render.insert("pdflatex".into(), Value::String(pdflatex.clone()));
        cli.insert("render".into(), Value::Table(render));
    }
    overlay(&mut merged, &Value::Table(cli));

    let mut config: Config = Confygery::new()
        .and_then(|mut reader| {
            reader.add_str(
                &toml::to_string(&merged)
                    .map_err(|e| confyg::ConfigError::TomlSerialize { source: e })?,
            )?;
            reader.build()
        })
        .map_err(|e| {
            ProblemariumError::new(
                ErrorCode::Config,
                Stage::Configuration,
                "configuration schema is invalid",
                None,
            )
            .caused_by(e)
        })?;
    config.source_root = source_root.clone();
    config.collection_name = request.collection.clone();
    if config.schema_version != 1 {
        return Err(ProblemariumError::new(
            ErrorCode::Config,
            Stage::Configuration,
            format!(
                "unsupported configuration schema_version {}",
                config.schema_version
            ),
            None,
        ));
    }
    let collection = config.collections.get(&request.collection).ok_or_else(|| {
        ProblemariumError::new(
            ErrorCode::Input,
            Stage::Configuration,
            format!("unknown collection '{}'", request.collection),
            None,
        )
    })?;
    if !collection.enabled {
        return Err(ProblemariumError::new(
            ErrorCode::Input,
            Stage::Configuration,
            format!("collection '{}' is disabled", request.collection),
            None,
        ));
    }
    validate_config(&mut config)?;
    let collection = config.collection().clone();
    let mut selected = None;
    for candidate in &collection.template_dirs {
        let candidate_path = relative_config_path(&source_root, candidate, "template directory")?;
        check_ancestors_no_symlinks(&source_root, &candidate_path)?;
        match fs::symlink_metadata(&candidate_path) {
            Ok(metadata) => {
                if metadata.file_type().is_symlink() || !metadata.is_dir() {
                    return Err(ProblemariumError::new(
                        ErrorCode::Input,
                        Stage::Configuration,
                        "template candidate is not a real directory",
                        Some(candidate_path),
                    ));
                }
                let header = relative_config_path(&candidate_path, &collection.header, "header")?;
                let placeholder =
                    relative_config_path(&candidate_path, &collection.placeholder, "placeholder")?;
                check_ancestors_no_symlinks(&candidate_path, &header)?;
                check_ancestors_no_symlinks(&candidate_path, &placeholder)?;
                if !header.is_file() || !placeholder.is_file() {
                    return Err(ProblemariumError::new(
                        ErrorCode::Input,
                        Stage::Configuration,
                        "selected template directory is incomplete; fallback is permitted only when the preferred directory is absent",
                        Some(candidate_path),
                    ));
                }
                selected = Some(candidate_path);
                break;
            }
            Err(error) if error.kind() == std::io::ErrorKind::NotFound => continue,
            Err(error) => {
                return Err(ProblemariumError::new(
                    ErrorCode::Io,
                    Stage::Configuration,
                    "cannot inspect template candidate",
                    Some(candidate_path),
                )
                .caused_by(error));
            }
        }
    }
    config.template_root = selected.ok_or_else(|| {
        ProblemariumError::new(
            ErrorCode::Input,
            Stage::Configuration,
            "no configured template directory exists",
            Some(source_root.clone()),
        )
    })?;
    Ok(config)
}

fn validate_config(config: &mut Config) -> Result<(), ProblemariumError> {
    if config.render.passes == 0 {
        return Err(ProblemariumError::new(
            ErrorCode::Config,
            Stage::Configuration,
            "render.passes must be greater than zero",
            None,
        ));
    }
    if !matches!(
        config.logging.level.as_str(),
        "trace" | "debug" | "info" | "warn" | "error" | "off"
    ) {
        return Err(ProblemariumError::new(
            ErrorCode::Config,
            Stage::Configuration,
            "logging.level must be trace, debug, info, warn, error, or off",
            None,
        ));
    }
    let collection = config
        .collections
        .get(&config.collection_name)
        .ok_or_else(|| {
            ProblemariumError::new(
                ErrorCode::Config,
                Stage::Configuration,
                "selected collection is missing",
                None,
            )
        })?;
    for path in [
        &collection.root,
        &collection.header,
        &collection.placeholder,
        &config.output.book_dir,
        &config.output.driver,
        &config.output.pdf,
        &config.output.inventory,
        &config.output.geometry,
        &config.output.snapshot_root,
    ] {
        ensure_relative(path, "configured file path")?;
    }
    for dir in &collection.template_dirs {
        ensure_relative(dir, "template directory")?;
    }
    if collection.encoding != "windows-1252" {
        return Err(ProblemariumError::new(
            ErrorCode::Config,
            Stage::Configuration,
            "only windows-1252 is supported by this collection profile",
            None,
        ));
    }
    config.compiled_directory_pattern =
        Some(Regex::new(&collection.directory_pattern).map_err(|e| {
            ProblemariumError::new(
                ErrorCode::Config,
                Stage::Configuration,
                format!("invalid directory_pattern: {e}"),
                None,
            )
            .caused_by(e)
        })?);
    config.compiled_exclude_directory = Some(
        Regex::new(&collection.exclude_directory_pattern).map_err(|e| {
            ProblemariumError::new(
                ErrorCode::Config,
                Stage::Configuration,
                format!("invalid exclude_directory_pattern: {e}"),
                None,
            )
            .caused_by(e)
        })?,
    );
    config.compiled_exclude_attachment = Some(
        Regex::new(&collection.exclude_attachment_pattern).map_err(|e| {
            ProblemariumError::new(
                ErrorCode::Config,
                Stage::Configuration,
                format!("invalid exclude_attachment_pattern: {e}"),
                None,
            )
            .caused_by(e)
        })?,
    );
    config.compiled_solution_script = Some(
        Regex::new(&collection.solution_script_pattern).map_err(|e| {
            ProblemariumError::new(
                ErrorCode::Config,
                Stage::Configuration,
                format!("invalid solution_script_pattern: {e}"),
                None,
            )
            .caused_by(e)
        })?,
    );
    config.primary_template_parts = parse_template(&collection.primary_template)?;
    config.solution_template_parts = parse_template(&collection.solution_template)?;
    let available = [
        "topic",
        "topic_order",
        "topic_name",
        "problem",
        "problem_order",
        "stem",
    ];
    for (label, parts) in [
        ("primary_template", &config.primary_template_parts),
        ("solution_template", &config.solution_template_parts),
    ] {
        if let Some(name) = parts.iter().find_map(|part| match part {
            TemplatePart::Capture(name) if !available.contains(&name.as_str()) => Some(name),
            _ => None,
        }) {
            return Err(ProblemariumError::new(
                ErrorCode::Config,
                Stage::Configuration,
                format!("{label} capture '{name}' is unavailable during discovery"),
                None,
            ));
        }
    }
    config.download_template_parts = parse_template(&config.output.downloads)?;
    let allowed_download = [
        "topic",
        "topic_order",
        "topic_name",
        "problem",
        "problem_order",
        "stem",
        "filename",
    ];
    if let Some(name) = config
        .download_template_parts
        .iter()
        .find_map(|part| match part {
            TemplatePart::Capture(name) if !allowed_download.contains(&name.as_str()) => Some(name),
            _ => None,
        })
    {
        return Err(ProblemariumError::new(
            ErrorCode::Config,
            Stage::Configuration,
            format!("output.downloads capture '{name}' is unavailable"),
            None,
        ));
    }
    let known_captures = [
        "topic",
        "topic_order",
        "topic_name",
        "problem",
        "problem_order",
        "stem",
    ];
    for capture in config
        .compiled_directory_pattern
        .as_ref()
        .into_iter()
        .flat_map(|regex| regex.capture_names().flatten())
    {
        if !known_captures.contains(&capture) {
            return Err(ProblemariumError::new(
                ErrorCode::Config,
                Stage::Configuration,
                format!("directory_pattern contains unknown capture '{capture}'"),
                None,
            ));
        }
    }
    for name in [
        "topic",
        "topic_order",
        "topic_name",
        "problem",
        "problem_order",
        "stem",
    ] {
        if !config
            .compiled_directory_pattern
            .as_ref()
            .is_some_and(|regex| {
                regex
                    .capture_names()
                    .flatten()
                    .any(|capture| capture == name)
            })
        {
            return Err(ProblemariumError::new(
                ErrorCode::Config,
                Stage::Configuration,
                format!("directory_pattern must define named capture '{name}'"),
                None,
            ));
        }
    }
    Ok(())
}

fn parse_template(value: &str) -> Result<Vec<TemplatePart>, ProblemariumError> {
    let allowed = [
        "topic",
        "problem",
        "stem",
        "filename",
        "topic_name",
        "topic_order",
        "problem_order",
    ];
    let mut parts = Vec::new();
    let mut literal = String::new();
    let mut chars = value.chars().peekable();
    while let Some(ch) = chars.next() {
        match ch {
            '{' if chars.peek() == Some(&'{') => {
                chars.next();
                literal.push('{');
            }
            '}' if chars.peek() == Some(&'}') => {
                chars.next();
                literal.push('}');
            }
            '{' => {
                if !literal.is_empty() {
                    parts.push(TemplatePart::Literal(std::mem::take(&mut literal)));
                }
                let mut name = String::new();
                loop {
                    match chars.next() {
                        Some('}') => break,
                        Some(c) => name.push(c),
                        None => {
                            return Err(ProblemariumError::new(
                                ErrorCode::Config,
                                Stage::Configuration,
                                "unclosed capture in template",
                                None,
                            ));
                        }
                    }
                }
                if !allowed.contains(&name.as_str()) {
                    return Err(ProblemariumError::new(
                        ErrorCode::Config,
                        Stage::Configuration,
                        format!("unknown template capture '{name}'"),
                        None,
                    ));
                }
                parts.push(TemplatePart::Capture(name));
            }
            '}' => {
                return Err(ProblemariumError::new(
                    ErrorCode::Config,
                    Stage::Configuration,
                    "unmatched closing brace in template",
                    None,
                ));
            }
            c => literal.push(c),
        }
    }
    if !literal.is_empty() {
        parts.push(TemplatePart::Literal(literal));
    }
    Ok(parts)
}

fn layer_from_str(content: &str, label: &str) -> Result<Value, ProblemariumError> {
    let mut reader = Confygery::new().map_err(|e| {
        ProblemariumError::new(
            ErrorCode::Config,
            Stage::Configuration,
            format!("cannot initialize configuration reader for {label}"),
            None,
        )
        .caused_by(e)
    })?;
    reader.add_str(content).map_err(|e| {
        ProblemariumError::new(
            ErrorCode::Config,
            Stage::Configuration,
            format!("cannot add {label} configuration source"),
            None,
        )
        .caused_by(e)
    })?;
    reader.build::<Value>().map_err(|e| {
        ProblemariumError::new(
            ErrorCode::Config,
            Stage::Configuration,
            format!("cannot parse {label} configuration source"),
            None,
        )
        .caused_by(e)
    })
}

fn layer_from_file(path: &Path, optional: bool) -> Result<Value, ProblemariumError> {
    let path_text = path.to_str().ok_or_else(|| {
        ProblemariumError::new(
            ErrorCode::Encoding,
            Stage::Configuration,
            "configuration path is not valid UTF-8",
            Some(path.to_path_buf()),
        )
    })?;
    if !path.exists() && optional {
        return Ok(Value::Table(Table::new()));
    }
    if !path.exists() {
        return Err(ProblemariumError::new(
            ErrorCode::Config,
            Stage::Configuration,
            "explicit configuration file does not exist",
            Some(path.to_path_buf()),
        ));
    }
    let mut reader = Confygery::new().map_err(|e| {
        ProblemariumError::new(
            ErrorCode::Config,
            Stage::Configuration,
            "cannot initialize configuration reader",
            Some(path.to_path_buf()),
        )
        .caused_by(e)
    })?;
    reader.add_file(path_text).map_err(|e| {
        ProblemariumError::new(
            ErrorCode::Config,
            Stage::Configuration,
            "cannot read configuration file",
            Some(path.to_path_buf()),
        )
        .caused_by(e)
    })?;
    reader.build::<Value>().map_err(|e| {
        ProblemariumError::new(
            ErrorCode::Config,
            Stage::Configuration,
            "cannot parse configuration file",
            Some(path.to_path_buf()),
        )
        .caused_by(e)
    })
}

fn environment_layer() -> Result<Value, ProblemariumError> {
    let mut root = Table::new();
    let mut render = Table::new();
    let mut logging = Table::new();
    for (key, value) in env::vars_os() {
        let Some(key_text) = key.to_str() else {
            if starts_with_ascii(&key, ENV_PREFIX.as_bytes()) {
                return Err(ProblemariumError::new(
                    ErrorCode::Config,
                    Stage::Configuration,
                    format!(
                        "environment variable name has unsupported bytes: {}",
                        os_bytes_hex(&key)
                    ),
                    None,
                ));
            }
            continue;
        };
        if !key_text.starts_with(ENV_PREFIX) {
            continue;
        }
        if !SUPPORTED_ENV.contains(&key_text) {
            return Err(ProblemariumError::new(
                ErrorCode::Config,
                Stage::Configuration,
                format!("unknown configuration environment variable '{key_text}'"),
                None,
            ));
        }
        let value_text = value.to_str().ok_or_else(|| {
            ProblemariumError::new(
                ErrorCode::Encoding,
                Stage::Configuration,
                format!(
                    "environment variable {key_text} has non-UTF-8 value bytes {}",
                    os_bytes_hex(&value)
                ),
                None,
            )
        })?;
        match key_text {
            "PROBLEMARIUM_RENDER_PDFLATEX" => {
                render.insert("pdflatex".into(), Value::String(value_text.to_owned()));
            }
            "PROBLEMARIUM_RENDER_PASSES" => {
                let parsed = value_text.parse::<i64>().map_err(|e| {
                    ProblemariumError::new(
                        ErrorCode::Config,
                        Stage::Configuration,
                        "PROBLEMARIUM_RENDER_PASSES must be an integer",
                        None,
                    )
                    .caused_by(e)
                })?;
                render.insert("passes".into(), Value::Integer(parsed));
            }
            "PROBLEMARIUM_LOGGING_LEVEL" => {
                logging.insert("level".into(), Value::String(value_text.to_owned()));
            }
            "PROBLEMARIUM_LOGGING_COLOURED" => {
                let parsed = match value_text {
                    "true" => true,
                    "false" => false,
                    _ => {
                        return Err(ProblemariumError::new(
                            ErrorCode::Config,
                            Stage::Configuration,
                            "PROBLEMARIUM_LOGGING_COLOURED must be 'true' or 'false'",
                            None,
                        ));
                    }
                };
                logging.insert("coloured".into(), Value::Boolean(parsed));
            }
            _ => unreachable!("supported names were checked"),
        }
    }
    if !render.is_empty() {
        root.insert("render".into(), Value::Table(render));
    }
    if !logging.is_empty() {
        root.insert("logging".into(), Value::Table(logging));
    }
    let serialized = toml::to_string(&Value::Table(root)).map_err(|e| {
        ProblemariumError::new(
            ErrorCode::Config,
            Stage::Configuration,
            "cannot serialize environment configuration",
            None,
        )
        .caused_by(e)
    })?;
    layer_from_str(&serialized, "environment")
}

fn overlay(base: &mut Value, later: &Value) {
    match (base, later) {
        (Value::Table(base), Value::Table(later)) => {
            for (key, value) in later {
                if let Some(existing) = base.get_mut(key) {
                    overlay(existing, value);
                } else {
                    base.insert(key.clone(), value.clone());
                }
            }
        }
        (base, later) => *base = later.clone(),
    }
}

fn relative_config_path(
    root: &Path,
    value: &str,
    label: &str,
) -> Result<PathBuf, ProblemariumError> {
    ensure_relative(value, label)?;
    Ok(root.join(value))
}

fn ensure_relative(value: &str, label: &str) -> Result<(), ProblemariumError> {
    let path = Path::new(value);
    if path.is_absolute()
        || path.components().any(|component| {
            matches!(
                component,
                Component::ParentDir | Component::RootDir | Component::Prefix(_)
            )
        })
    {
        return Err(ProblemariumError::new(
            ErrorCode::Config,
            Stage::Configuration,
            format!("{label} must be relative and cannot traverse its root: {value}"),
            Some(path.to_path_buf()),
        ));
    }
    Ok(())
}

fn check_ancestors_no_symlinks(root: &Path, target: &Path) -> Result<(), ProblemariumError> {
    let relative = target.strip_prefix(root).map_err(|_| {
        ProblemariumError::new(
            ErrorCode::Config,
            Stage::Configuration,
            "configured path escapes its root",
            Some(target.to_path_buf()),
        )
    })?;
    let mut current = root.to_path_buf();
    for component in relative.components() {
        current.push(component);
        match fs::symlink_metadata(&current) {
            Ok(metadata) if metadata.file_type().is_symlink() => {
                return Err(ProblemariumError::new(
                    ErrorCode::Input,
                    Stage::Configuration,
                    "symlinked template path is not supported",
                    Some(current),
                ));
            }
            Ok(_) => {}
            Err(error) if error.kind() == std::io::ErrorKind::NotFound => break,
            Err(error) => {
                return Err(ProblemariumError::new(
                    ErrorCode::Io,
                    Stage::Configuration,
                    "cannot inspect configured path",
                    Some(current),
                )
                .caused_by(error));
            }
        }
    }
    Ok(())
}

fn utf8_path(path: &Path, label: &str) -> Result<PathBuf, ProblemariumError> {
    if path.to_str().is_none() {
        return Err(ProblemariumError::new(
            ErrorCode::Encoding,
            Stage::Configuration,
            format!(
                "{label} path is not valid UTF-8 (bytes {})",
                path_bytes_hex(path)
            ),
            Some(path.to_path_buf()),
        ));
    }
    Ok(path.to_path_buf())
}

fn path_bytes_hex(path: &Path) -> String {
    os_bytes_hex(path.as_os_str())
}

fn os_bytes_hex(value: &OsStr) -> String {
    #[cfg(unix)]
    {
        use std::os::unix::ffi::OsStrExt;
        value
            .as_bytes()
            .iter()
            .map(|byte| format!("{byte:02x}"))
            .collect::<String>()
    }
    #[cfg(not(unix))]
    value
        .to_string_lossy()
        .as_bytes()
        .iter()
        .map(|byte| format!("{byte:02x}"))
        .collect::<String>()
}

fn starts_with_ascii(value: &OsStr, prefix: &[u8]) -> bool {
    #[cfg(unix)]
    {
        use std::os::unix::ffi::OsStrExt;
        value.as_bytes().starts_with(prefix)
    }
    #[cfg(not(unix))]
    value.to_string_lossy().as_bytes().starts_with(prefix)
}
