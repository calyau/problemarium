use crate::collection::{
    Attachment, AttachmentRole, Inventory, Problem, ProblemId, SolutionState, Topic,
};
use crate::config::{Config, TemplatePart};
use crate::directory::Directory;
use crate::error::{ErrorCode, ProblemariumError, Stage, io_error};
use encoding_rs::WINDOWS_1252;
use regex::Regex;
use rustix::fs::FileType;
use sha2::{Digest, Sha256};
use std::collections::{BTreeMap, BTreeSet, HashMap};
use std::fs;
use std::path::{Path, PathBuf};

pub(crate) fn discover(config: &Config) -> Result<Inventory, ProblemariumError> {
    discover_inner(config, None)
}

pub(crate) fn discover_at(
    config: &Config,
    anchor: &Directory,
) -> Result<Inventory, ProblemariumError> {
    discover_inner(config, Some(anchor))
}

fn discover_inner(
    config: &Config,
    anchor: Option<&Directory>,
) -> Result<Inventory, ProblemariumError> {
    let source = SourceAccess {
        root: config.source_root(),
        anchor,
    };
    let collection = config.collection();
    let collection_root = crate::path_from_config(config.source_root(), &collection.root)?;
    source.reject_symlinks(&collection_root)?;
    if source.entry_type(&collection_root)? != FileType::Directory {
        return Err(ProblemariumError::new(
            ErrorCode::Input,
            Stage::Discovery,
            "source collection is missing or is not a directory",
            Some(collection_root),
        ));
    }
    let mut topic_dirs = child_directories(&source, &collection_root)?;
    topic_dirs.retain(|(name, _)| !config.exclude_directory_regex().is_match(name));
    topic_dirs.sort_by(|(a, _), (b, _)| a.as_bytes().cmp(b.as_bytes()));
    if topic_dirs.is_empty() {
        return Err(ProblemariumError::new(
            ErrorCode::Input,
            Stage::Discovery,
            "no topics found",
            Some(collection_root),
        ));
    }

    let mut topics = Vec::new();
    let mut seen_topic_orders = BTreeSet::new();
    for (topic_name, topic_path) in topic_dirs {
        let mut problem_dirs = child_directories(&source, &topic_path)?;
        problem_dirs.retain(|(name, _)| !config.exclude_directory_regex().is_match(name));
        problem_dirs.sort_by(|(a, _), (b, _)| a.as_bytes().cmp(b.as_bytes()));
        let mut problems = Vec::new();
        let mut topic_captures = None;
        let mut seen_problem_orders = BTreeSet::new();
        for (problem_name, problem_path) in problem_dirs {
            let relative = format!("{topic_name}/{problem_name}");
            let Some(captures) = config.directory_regex().captures(&relative) else {
                return Err(ProblemariumError::new(
                    ErrorCode::Input,
                    Stage::Discovery,
                    format!("problem directory does not match configured pattern: {relative}"),
                    Some(problem_path),
                ));
            };
            let captured_topic = capture(&captures, "topic", &problem_path)?;
            if captured_topic != topic_name {
                return Err(ProblemariumError::new(
                    ErrorCode::Input,
                    Stage::Discovery,
                    "directory pattern topic capture differs from its path component",
                    Some(problem_path),
                ));
            }
            let topic_order = capture(&captures, "topic_order", &problem_path)?;
            if collection.validate_order_identifiers
                && !seen_topic_orders.insert(topic_order.to_owned())
                && topic_captures.is_none()
            {
                return Err(ProblemariumError::new(
                    ErrorCode::Input,
                    Stage::Discovery,
                    format!("duplicate topic identifier {topic_order}"),
                    Some(topic_path.clone()),
                ));
            }
            let problem_order = capture(&captures, "problem_order", &problem_path)?;
            if collection.validate_order_identifiers
                && !seen_problem_orders.insert(problem_order.to_owned())
            {
                return Err(ProblemariumError::new(
                    ErrorCode::Input,
                    Stage::Discovery,
                    format!("duplicate problem identifier {problem_order} in topic {topic_name}"),
                    Some(problem_path),
                ));
            }
            let captured_topic_name = capture(&captures, "topic_name", &problem_path)?.to_owned();
            topic_captures = Some((captured_topic_name.clone(), topic_order.to_owned()));
            let stem = capture(&captures, "stem", &problem_path)?.to_owned();
            let topic_display = if collection.topic_display.remove_order_prefix {
                captured_topic_name.clone()
            } else {
                topic_name.clone()
            };
            let topic_display = if collection.topic_display.hyphens_to_spaces {
                topic_display.replace('-', " ")
            } else {
                topic_display
            };
            let problem = discover_problem(
                config,
                &topic_name,
                &problem_name,
                &stem,
                &topic_display,
                &captures,
                problem_path,
                &source,
            )?;
            problems.push(problem);
        }
        if problems.is_empty() {
            return Err(ProblemariumError::new(
                ErrorCode::Input,
                Stage::Discovery,
                format!("no problems in topic '{topic_name}'"),
                Some(topic_path),
            ));
        }
        let (display_source, _) = topic_captures.ok_or_else(|| {
            ProblemariumError::new(
                ErrorCode::Input,
                Stage::Discovery,
                "topic has no matching problem directories",
                Some(topic_path.clone()),
            )
        })?;
        let display_name = if collection.topic_display.remove_order_prefix {
            display_source
        } else {
            topic_name.clone()
        };
        let display_name = if collection.topic_display.hyphens_to_spaces {
            display_name.replace('-', " ")
        } else {
            display_name
        };
        topics.push(Topic {
            name: topic_name,
            display_name,
            problems,
        });
    }
    topics.sort_by(|a, b| a.name.as_bytes().cmp(b.name.as_bytes()));

    let mut alias_targets: HashMap<String, usize> = HashMap::new();
    for problem in topics.iter().flat_map(|topic| &topic.problems) {
        *alias_targets.entry(problem.title.clone()).or_default() += 1;
        *alias_targets
            .entry(format!("{} Solution", problem.title))
            .or_default() += 1;
    }
    for problem in topics.iter_mut().flat_map(|topic| &mut topic.problems) {
        let p_alias = problem.title.clone();
        let s_alias = format!("{} Solution", problem.title);
        problem.problem_aliases = (alias_targets.get(&p_alias) == Some(&1))
            .then_some(p_alias)
            .into_iter()
            .collect();
        problem.solution_aliases = (alias_targets.get(&s_alias) == Some(&1))
            .then_some(s_alias)
            .into_iter()
            .collect();
    }

    Ok(Inventory {
        collection: collection.root.clone(),
        reference_namespace: collection.identity_namespace.clone(),
        alias_policy:
            "legacy display-title alias emitted only when unique in this book P+S candidate pool"
                .to_owned(),
        topics,
        source_root: config.source_root().to_path_buf(),
        collection_root,
        template_root: config.template_root().to_path_buf(),
        header_path: config.template_root().join(&collection.header),
        placeholder_path: config.template_root().join(&collection.placeholder),
        source_anchor: anchor.cloned(),
    })
}

#[allow(clippy::too_many_arguments)]
fn discover_problem(
    config: &Config,
    topic: &str,
    problem: &str,
    stem: &str,
    topic_title: &str,
    captures: &regex::Captures<'_>,
    directory: PathBuf,
    source: &SourceAccess<'_>,
) -> Result<Problem, ProblemariumError> {
    let files = child_files(source, &directory)?;
    let capture_values = capture_values(topic, problem, stem, captures);
    let primary_name = interpolate(config.primary_template_parts(), &capture_values)?;
    let solution_name = interpolate(config.solution_template_parts(), &capture_values)?;
    let primary = select_file(&files, &primary_name, false, &directory)?.ok_or_else(|| {
        ProblemariumError::new(
            ErrorCode::Input,
            Stage::Discovery,
            "required primary source is missing",
            Some(directory.clone()),
        )
    })?;
    let solution = select_file(&files, &solution_name, true, &directory)?;
    let title = read_title(source, &primary)?;
    let primary_text = read_cp1252_from(source, &primary, "cannot read TeX source")?;
    let primary_uncommented = tex_uncomment(&primary_text);
    let mut figures = figure_map(source, &directory, &primary, &primary_uncommented)?;
    let solution_state = match &solution {
        None => SolutionState::Absent,
        Some(path) => {
            let solution_source = read_cp1252_from(source, path, "cannot read TeX source")?;
            figures.extend(figure_map(
                source,
                &directory,
                path,
                &tex_uncomment(&solution_source),
            )?);
            classify_solution(&solution_source)
        }
    };

    let mut scripts = Vec::new();
    let mut movies = Vec::new();
    for (name, _) in &files {
        if config
            .collection()
            .script_extensions
            .iter()
            .any(|ext| extension_matches(name, ext))
            && !config.exclude_attachment_regex().is_match(name)
        {
            scripts.push(name.clone());
        }
        if config
            .collection()
            .movie_extensions
            .iter()
            .any(|ext| extension_matches(name, ext))
            && !config.exclude_attachment_regex().is_match(name)
        {
            movies.push(name.clone());
        }
    }
    scripts.sort_by(|a, b| a.as_bytes().cmp(b.as_bytes()));
    movies.sort_by(|a, b| a.as_bytes().cmp(b.as_bytes()));
    let (solution_scripts, problem_scripts): (Vec<_>, Vec<_>) = scripts
        .into_iter()
        .partition(|name| config.solution_script_regex().is_match(name));
    let topic_order = capture(captures, "topic_order", &directory)?.to_owned();
    let topic_name = capture(captures, "topic_name", &directory)?.to_owned();
    let problem_order = capture(captures, "problem_order", &directory)?.to_owned();
    let reference_problem = format!(
        "id:{}/{}/{}/P",
        config.collection().identity_namespace,
        topic,
        problem
    );
    let reference_solution = format!(
        "id:{}/{}/{}/S",
        config.collection().identity_namespace,
        topic,
        problem
    );
    let relative_primary = primary.strip_prefix(config.source_root()).map_err(|_| {
        ProblemariumError::new(
            ErrorCode::Input,
            Stage::Discovery,
            "primary source escaped source root",
            Some(primary.clone()),
        )
    })?;
    let relative_solution = solution
        .as_ref()
        .map(|path| {
            path.strip_prefix(config.source_root())
                .map(Path::to_path_buf)
        })
        .transpose()
        .map_err(|_| {
            ProblemariumError::new(
                ErrorCode::Input,
                Stage::Discovery,
                "solution source escaped source root",
                solution.clone().or(Some(primary.clone())),
            )
        })?;
    let relative_primary = relative_primary
        .to_str()
        .ok_or_else(|| encoding_error(&primary))?
        .replace('\\', "/");
    let relative_solution_string = relative_solution
        .as_ref()
        .map(|rel| {
            rel.to_str()
                .map(|text| text.replace('\\', "/"))
                .ok_or_else(|| encoding_error(&config.source_root().join(rel)))
        })
        .transpose()?;
    let id = ProblemId::new(format!("{topic}/{problem}"));
    Ok(Problem {
        id,
        topic: topic.to_owned(),
        topic_title: topic_title.to_owned(),
        topic_order,
        topic_name,
        problem_order,
        problem: problem.to_owned(),
        stem: stem.to_owned(),
        title,
        primary: primary
            .file_name()
            .and_then(|n| n.to_str())
            .ok_or_else(|| encoding_error(&primary))?
            .to_owned(),
        solution: solution
            .as_ref()
            .map(|path| {
                path.file_name()
                    .and_then(|n| n.to_str())
                    .map(str::to_owned)
                    .ok_or_else(|| encoding_error(path))
            })
            .transpose()?,
        solution_state,
        problem_scripts,
        solution_scripts,
        movies,
        figures,
        source_path: primary,
        solution_path: relative_solution.map(|rel| config.source_root().join(rel)),
        source_relative: relative_primary,
        solution_relative: relative_solution_string,
        reference_problem,
        reference_solution,
        problem_aliases: Vec::new(),
        solution_aliases: Vec::new(),
    })
}

fn capture_values<'a>(
    topic: &'a str,
    problem: &'a str,
    stem: &'a str,
    captures: &regex::Captures<'_>,
) -> BTreeMap<String, String> {
    let mut values = BTreeMap::new();
    values.insert("topic".into(), topic.to_owned());
    values.insert("problem".into(), problem.to_owned());
    values.insert("stem".into(), stem.to_owned());
    for name in ["topic_name", "topic_order", "problem_order"] {
        if let Some(value) = captures.name(name) {
            values.insert(name.into(), value.as_str().to_owned());
        }
    }
    values
}

fn expand_template(
    parts: &[TemplatePart],
    values: &BTreeMap<String, String>,
) -> Result<String, ProblemariumError> {
    let mut result = String::new();
    for part in parts {
        match part {
            TemplatePart::Literal(text) => result.push_str(text),
            TemplatePart::Capture(name) => result.push_str(values.get(name).ok_or_else(|| {
                ProblemariumError::new(
                    ErrorCode::Config,
                    Stage::Configuration,
                    format!("template capture '{name}' is unavailable"),
                    None,
                )
            })?),
        }
    }
    Ok(result)
}

fn interpolate(
    parts: &[TemplatePart],
    values: &BTreeMap<String, String>,
) -> Result<String, ProblemariumError> {
    let result = expand_template(parts, values)?;
    if result.is_empty()
        || Path::new(&result).is_absolute()
        || result.contains('/')
        || result.contains('\\')
        || result == "."
        || result == ".."
    {
        return Err(ProblemariumError::new(
            ErrorCode::Config,
            Stage::Configuration,
            format!("template result must be one safe filename: {result}"),
            None,
        ));
    }
    Ok(result)
}

fn select_file(
    files: &[(String, PathBuf)],
    wanted: &str,
    optional: bool,
    directory: &Path,
) -> Result<Option<PathBuf>, ProblemariumError> {
    let mut matches: Vec<_> = files
        .iter()
        .filter(|(name, _)| name.eq_ignore_ascii_case(wanted))
        .collect();
    matches.sort_by(|a, b| a.0.as_bytes().cmp(b.0.as_bytes()));
    if matches.len() > 1 {
        return Err(ProblemariumError::new(
            ErrorCode::Input,
            Stage::Discovery,
            format!(
                "ambiguous case-insensitive match for '{wanted}': {}",
                matches
                    .iter()
                    .map(|(name, _)| name.as_str())
                    .collect::<Vec<_>>()
                    .join(", ")
            ),
            Some(directory.to_path_buf()),
        ));
    }
    if let Some((_, path)) = matches.first() {
        return Ok(Some(path.to_path_buf()));
    }
    if optional {
        Ok(None)
    } else {
        Err(ProblemariumError::new(
            ErrorCode::Input,
            Stage::Discovery,
            format!("missing required input '{wanted}'"),
            Some(directory.to_path_buf()),
        ))
    }
}

fn child_directories(
    source: &SourceAccess<'_>,
    directory: &Path,
) -> Result<Vec<(String, PathBuf)>, ProblemariumError> {
    let mut result = Vec::new();
    for (name, path, kind) in source.entries(directory)? {
        if kind == FileType::Directory {
            result.push((entry_name(&name, &path)?, path));
        }
    }
    Ok(result)
}

fn child_files(
    source: &SourceAccess<'_>,
    directory: &Path,
) -> Result<Vec<(String, PathBuf)>, ProblemariumError> {
    let mut result = Vec::new();
    for (name, path, kind) in source.entries(directory)? {
        if kind == FileType::RegularFile {
            result.push((entry_name(&name, &path)?, path));
        }
    }
    result.sort_by(|a, b| a.0.as_bytes().cmp(b.0.as_bytes()));
    Ok(result)
}

fn entry_name(name: &std::ffi::OsStr, path: &Path) -> Result<String, ProblemariumError> {
    name.to_str()
        .map(str::to_owned)
        .ok_or_else(|| encoding_error(path))
}

impl SourceAccess<'_> {
    fn entry_type(&self, path: &Path) -> Result<FileType, ProblemariumError> {
        if let Some(anchor) = self.anchor {
            let relative = path.strip_prefix(self.root).map_err(|_| {
                ProblemariumError::new(
                    ErrorCode::Input,
                    Stage::Discovery,
                    "snapshot entry escaped held root",
                    Some(path.to_path_buf()),
                )
            })?;
            anchor.entry_type(relative).map_err(|error| {
                io_error(
                    ErrorCode::Io,
                    Stage::Discovery,
                    "cannot inspect source entry",
                    path,
                    error,
                )
            })
        } else {
            let metadata = fs::symlink_metadata(path).map_err(|error| {
                io_error(
                    ErrorCode::Io,
                    Stage::Discovery,
                    "cannot inspect source entry",
                    path,
                    error,
                )
            })?;
            Ok(if metadata.file_type().is_symlink() {
                FileType::Symlink
            } else if metadata.is_dir() {
                FileType::Directory
            } else if metadata.is_file() {
                FileType::RegularFile
            } else {
                FileType::Unknown
            })
        }
    }

    fn entries(
        &self,
        directory: &Path,
    ) -> Result<Vec<(std::ffi::OsString, PathBuf, FileType)>, ProblemariumError> {
        if let Some(anchor) = self.anchor {
            let relative = directory.strip_prefix(self.root).map_err(|_| {
                ProblemariumError::new(
                    ErrorCode::Input,
                    Stage::Discovery,
                    "snapshot directory escaped held root",
                    Some(directory.to_path_buf()),
                )
            })?;
            let names = anchor.list_dir(relative).map_err(|error| {
                io_error(
                    ErrorCode::Io,
                    Stage::Discovery,
                    "cannot list held source directory",
                    directory,
                    error,
                )
            })?;
            names
                .into_iter()
                .map(|name| {
                    let path = directory.join(&name);
                    let relative_entry = relative.join(&name);
                    let kind = anchor.entry_type(&relative_entry).map_err(|error| {
                        io_error(
                            ErrorCode::Io,
                            Stage::Discovery,
                            "cannot inspect held source entry",
                            &path,
                            error,
                        )
                    })?;
                    Ok((name, path, kind))
                })
                .collect()
        } else {
            let entries = fs::read_dir(directory).map_err(|error| {
                io_error(
                    ErrorCode::Io,
                    Stage::Discovery,
                    "cannot list source directory",
                    directory,
                    error,
                )
            })?;
            entries
                .map(|entry| {
                    let entry = entry.map_err(|error| {
                        io_error(
                            ErrorCode::Io,
                            Stage::Discovery,
                            "cannot read source directory entry",
                            directory,
                            error,
                        )
                    })?;
                    let path = entry.path();
                    let kind = entry.file_type().map_err(|error| {
                        io_error(
                            ErrorCode::Io,
                            Stage::Discovery,
                            "cannot inspect source entry",
                            &path,
                            error,
                        )
                    })?;
                    let kind = if kind.is_symlink() {
                        FileType::Symlink
                    } else if kind.is_dir() {
                        FileType::Directory
                    } else if kind.is_file() {
                        FileType::RegularFile
                    } else {
                        FileType::Unknown
                    };
                    Ok((entry.file_name(), path, kind))
                })
                .collect()
        }
    }

    fn read_file(&self, path: &Path, action: &str) -> Result<Vec<u8>, ProblemariumError> {
        if let Some(anchor) = self.anchor {
            let relative = path.strip_prefix(self.root).map_err(|_| {
                ProblemariumError::new(
                    ErrorCode::Input,
                    Stage::Discovery,
                    "snapshot file escaped held root",
                    Some(path.to_path_buf()),
                )
            })?;
            anchor
                .read_file(relative)
                .map_err(|error| io_error(ErrorCode::Io, Stage::Discovery, action, path, error))
        } else {
            fs::read(path)
                .map_err(|error| io_error(ErrorCode::Io, Stage::Discovery, action, path, error))
        }
    }

    fn reject_symlinks(&self, root: &Path) -> Result<(), ProblemariumError> {
        let kind = self.entry_type(root)?;
        if kind == FileType::Symlink {
            return Err(ProblemariumError::new(
                ErrorCode::Input,
                Stage::Discovery,
                "source symlink is not supported",
                Some(root.to_path_buf()),
            ));
        }
        if kind != FileType::Directory {
            return Ok(());
        }
        for (_, path, kind) in self.entries(root)? {
            if kind == FileType::Symlink {
                return Err(ProblemariumError::new(
                    ErrorCode::Input,
                    Stage::Discovery,
                    "source symlink is not supported",
                    Some(path),
                ));
            }
            if kind == FileType::Directory {
                self.reject_symlinks(&path)?;
            }
        }
        Ok(())
    }
}

struct SourceAccess<'a> {
    root: &'a Path,
    anchor: Option<&'a Directory>,
}

fn read_title(source: &SourceAccess<'_>, path: &Path) -> Result<String, ProblemariumError> {
    let bytes = source.read_file(path, "cannot read primary source")?;
    let decoded = decode_cp1252(&bytes, path, Stage::Discovery)?;
    let first = decoded.split(['\n', '\r']).next().unwrap_or_default();
    Ok(first.replace('%', "").trim().to_owned())
}

fn read_cp1252_from(
    source: &SourceAccess<'_>,
    path: &Path,
    action: &str,
) -> Result<String, ProblemariumError> {
    let bytes = source.read_file(path, action)?;
    decode_cp1252(&bytes, path, Stage::Discovery)
}

pub(crate) fn read_cp1252_at(
    path: &Path,
    root: &Path,
    anchor: Option<&Directory>,
) -> Result<String, ProblemariumError> {
    let source = SourceAccess { root, anchor };
    read_cp1252_from(&source, path, "cannot read TeX source")
}

pub(crate) fn decode_cp1252(
    bytes: &[u8],
    path: &Path,
    stage: Stage,
) -> Result<String, ProblemariumError> {
    if let Some((offset, byte)) = bytes
        .iter()
        .copied()
        .enumerate()
        .find(|(_, byte)| matches!(*byte, 0x81 | 0x8D | 0x8F | 0x90 | 0x9D))
    {
        return Err(ProblemariumError::new(
            ErrorCode::Encoding,
            stage,
            format!("undefined Windows-1252 byte 0x{byte:02X} at byte offset {offset}"),
            Some(path.to_path_buf()),
        ));
    }
    Ok(WINDOWS_1252
        .decode_without_bom_handling(bytes)
        .0
        .into_owned())
}

fn classify_solution(source: &str) -> SolutionState {
    let uncommented = tex_uncomment(source);
    let normalized = uncommented.split_whitespace().collect::<Vec<_>>().join(" ");
    if normalized.is_empty() || normalized == "The solution for this problem is not available." {
        SolutionState::Placeholder
    } else {
        SolutionState::Nonempty
    }
}

pub(crate) fn tex_uncomment(source: &str) -> String {
    let normalized = source.replace("\r\n", "\n").replace('\r', "\n");
    let mut output = String::with_capacity(normalized.len());
    let mut comment = false;
    let mut slashes = 0usize;
    for ch in normalized.chars() {
        if ch == '\n' {
            output.push(ch);
            comment = false;
            slashes = 0;
            continue;
        }
        if comment {
            continue;
        }
        if ch == '%' {
            if slashes % 2 == 1 {
                output.push(ch);
            } else {
                comment = true;
                continue;
            }
        } else {
            output.push(ch);
        }
        slashes = if ch == '\\' { slashes + 1 } else { 0 };
    }
    output
}

fn figure_map(
    source_access: &SourceAccess<'_>,
    directory: &Path,
    tex_path: &Path,
    source_text: &str,
) -> Result<BTreeMap<String, String>, ProblemariumError> {
    let expression = Regex::new(r"\\fig\s*\{([^{}]+)\}").map_err(|e| {
        ProblemariumError::new(
            ErrorCode::Input,
            Stage::Discovery,
            "internal figure pattern is invalid",
            Some(tex_path.to_path_buf()),
        )
        .caused_by(e)
    })?;
    let mut requested = BTreeSet::new();
    for captures in expression.captures_iter(source_text) {
        if let Some(token) = captures.get(1) {
            requested.insert(token.as_str().to_owned());
        }
    }
    let files = child_files(source_access, directory)?;
    let pdfs: Vec<_> = files
        .into_iter()
        .filter(|(name, _)| name.to_ascii_lowercase().ends_with(".pdf"))
        .collect();
    let mut result = BTreeMap::new();
    for token in requested {
        let wanted = format!("{token}.pdf");
        let matches: Vec<_> = pdfs
            .iter()
            .filter(|(name, _)| name.eq_ignore_ascii_case(&wanted))
            .collect();
        if matches.is_empty() {
            return Err(ProblemariumError::new(
                ErrorCode::Input,
                Stage::Discovery,
                format!("missing figure '{wanted}' referenced by source"),
                Some(tex_path.to_path_buf()),
            ));
        }
        if matches.len() > 1 {
            return Err(ProblemariumError::new(
                ErrorCode::Input,
                Stage::Discovery,
                format!("ambiguous figure '{wanted}' referenced by source"),
                Some(tex_path.to_path_buf()),
            ));
        }
        result.insert(token, matches[0].0.clone());
    }
    Ok(result)
}

fn extension_matches(name: &str, extension: &str) -> bool {
    Path::new(name)
        .extension()
        .and_then(|ext| ext.to_str())
        .is_some_and(|ext| ext.eq_ignore_ascii_case(extension.trim_start_matches('.')))
}

fn capture<'a>(
    captures: &'a regex::Captures<'_>,
    name: &str,
    path: &Path,
) -> Result<&'a str, ProblemariumError> {
    captures
        .name(name)
        .map(|value| value.as_str())
        .ok_or_else(|| {
            ProblemariumError::new(
                ErrorCode::Config,
                Stage::Configuration,
                format!("directory pattern is missing capture '{name}'"),
                Some(path.to_path_buf()),
            )
        })
}

fn encoding_error(path: &Path) -> ProblemariumError {
    #[cfg(unix)]
    let bytes = {
        use std::os::unix::ffi::OsStrExt;
        path.as_os_str()
            .as_bytes()
            .iter()
            .map(|byte| format!("{byte:02x}"))
            .collect::<String>()
    };
    #[cfg(not(unix))]
    let bytes = path
        .to_string_lossy()
        .as_bytes()
        .iter()
        .map(|byte| format!("{byte:02x}"))
        .collect::<String>();
    ProblemariumError::new(
        ErrorCode::Encoding,
        Stage::Discovery,
        format!("source path is not valid UTF-8 (bytes {bytes})"),
        Some(path.to_path_buf()),
    )
}

pub(crate) fn attachment_records(
    inventory: &Inventory,
    output: &Path,
    downloads_template: &[TemplatePart],
) -> Result<Vec<Attachment>, ProblemariumError> {
    let mut records = Vec::new();
    for problem in inventory.problems() {
        let mut files = Vec::new();
        files.extend(
            problem
                .problem_scripts
                .iter()
                .map(|file| (file.clone(), AttachmentRole::Problem)),
        );
        files.extend(
            problem
                .solution_scripts
                .iter()
                .map(|file| (file.clone(), AttachmentRole::Solution)),
        );
        files.extend(
            problem
                .movies
                .iter()
                .map(|file| (file.clone(), AttachmentRole::Problem)),
        );
        for (filename, role) in files {
            let source_path = problem
                .source_path
                .parent()
                .ok_or_else(|| {
                    ProblemariumError::new(
                        ErrorCode::Input,
                        Stage::Generation,
                        "primary source has no parent",
                        Some(problem.source_path.clone()),
                    )
                })?
                .join(&filename);
            let source = source_path
                .strip_prefix(&inventory.source_root)
                .map_err(|_| {
                    ProblemariumError::new(
                        ErrorCode::Input,
                        Stage::Generation,
                        "attachment source escaped source root",
                        Some(source_path.clone()),
                    )
                })?
                .to_string_lossy()
                .replace('\\', "/");
            let mut values = BTreeMap::new();
            values.insert("topic".to_owned(), problem.topic.clone());
            values.insert("problem".to_owned(), problem.problem.clone());
            values.insert("stem".to_owned(), problem.stem.clone());
            values.insert("filename".to_owned(), filename.clone());
            values.insert("topic_name".to_owned(), problem.topic_name.clone());
            values.insert("topic_order".to_owned(), problem.topic_order.clone());
            values.insert("problem_order".to_owned(), problem.problem_order.clone());
            let destination = expand_template(downloads_template, &values)?;
            let path = output.join(&destination);
            if !path.starts_with(output) {
                return Err(ProblemariumError::new(
                    ErrorCode::Config,
                    Stage::Generation,
                    "download destination escapes output workspace",
                    Some(path),
                ));
            }
            let bytes = if let Some(anchor) = &inventory.source_anchor {
                let relative = source_path
                    .strip_prefix(&inventory.source_root)
                    .map_err(|_| {
                        ProblemariumError::new(
                            ErrorCode::Input,
                            Stage::Generation,
                            "attachment escaped held snapshot root",
                            Some(source_path.clone()),
                        )
                    })?;
                anchor.read_file(relative).map_err(|e| {
                    io_error(
                        ErrorCode::Io,
                        Stage::Generation,
                        "cannot read attachment from held snapshot",
                        &source_path,
                        e,
                    )
                })?
            } else {
                fs::read(&source_path).map_err(|e| {
                    io_error(
                        ErrorCode::Io,
                        Stage::Generation,
                        "cannot read attachment",
                        &source_path,
                        e,
                    )
                })?
            };
            let sha256 = format!("{:x}", Sha256::digest(&bytes));
            records.push(Attachment {
                source,
                destination,
                filename,
                role,
                sha256,
            });
        }
    }
    Ok(records)
}

#[cfg(test)]
mod tests {
    use super::{TemplatePart, expand_template, interpolate};
    use std::collections::BTreeMap;

    #[test]
    fn template_expansion_does_not_reparse_capture_values() {
        let parts = [
            TemplatePart::Capture("topic".to_owned()),
            TemplatePart::Literal("/".to_owned()),
            TemplatePart::Capture("filename".to_owned()),
        ];
        let values = BTreeMap::from([
            ("topic".to_owned(), "{filename}".to_owned()),
            ("filename".to_owned(), "actual.m".to_owned()),
        ]);

        assert_eq!(
            expand_template(&parts, &values).expect("all captures are supplied"),
            "{filename}/actual.m"
        );
    }

    #[test]
    fn template_expansion_reports_unavailable_capture() {
        let parts = [TemplatePart::Capture("filename".to_owned())];
        let error = expand_template(&parts, &BTreeMap::new())
            .expect_err("the filename capture is unavailable");

        assert_eq!(error.code, crate::error::ErrorCode::Config);
        assert_eq!(error.message, "template capture 'filename' is unavailable");
    }

    #[test]
    fn filename_interpolation_still_rejects_paths() {
        let parts = [TemplatePart::Literal("../outside.m".to_owned())];

        assert!(interpolate(&parts, &BTreeMap::new()).is_err());
    }
}
