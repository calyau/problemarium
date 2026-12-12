use crate::collection::{Attachment, Inventory, Problem, SolutionState};
use crate::error::{ErrorCode, ProblemariumError, Stage};
use encoding_rs::WINDOWS_1252;
use serde_json::json;
use std::collections::BTreeMap;
use std::fs;
use std::path::Path;

pub(crate) fn write_driver(
    inventory: &Inventory,
    destination: &Path,
) -> Result<(), ProblemariumError> {
    let mut text = String::new();
    let problems: Vec<_> = inventory.problems().collect();
    let stable: BTreeMap<_, _> = problems
        .iter()
        .flat_map(|problem| {
            [
                problem.reference_problem.clone(),
                problem.reference_solution.clone(),
            ]
        })
        .map(|key| (key.clone(), key))
        .collect();
    for key in stable.keys() {
        text.push_str("\\pmDeclareStable{");
        text.push_str(&tex_escape_arg(key));
        text.push_str("}\n");
    }
    let mut alias_targets: BTreeMap<String, Vec<String>> = BTreeMap::new();
    for problem in &problems {
        alias_targets
            .entry(problem.title.clone())
            .or_default()
            .push(problem.reference_problem.clone());
        alias_targets
            .entry(format!("{} Solution", problem.title))
            .or_default()
            .push(problem.reference_solution.clone());
    }
    let mut unique_alias = BTreeMap::new();
    for (alias, targets) in alias_targets {
        if targets.len() == 1 {
            let target = &targets[0];
            text.push_str("\\pmDeclareAlias{");
            text.push_str(&tex_escape_arg(&alias));
            text.push_str("}{");
            text.push_str(&tex_escape_arg(target));
            text.push_str("}\n");
            unique_alias.insert(target.clone(), alias);
        } else {
            text.push_str("\\pmDeclareAmbiguous{");
            text.push_str(&tex_escape_arg(&alias));
            text.push_str("}\n");
        }
    }
    text.push_str("\\chapter{Problems}\n");
    for topic in &inventory.topics {
        text.push_str(&format!(
            "\\topic{{{}}}{{{}}}\n",
            tex_escape_arg(&topic.display_name),
            tex_escape_arg(&topic.name)
        ));
        for problem in &topic.problems {
            text.push_str("\\begingroup\n");
            write_figure_definitions(&mut text, problem);
            let alias = unique_alias
                .get(&problem.reference_problem)
                .map(String::as_str)
                .unwrap_or("");
            text.push_str(&format!(
                "\\inputproblem{{{}}}{{{}}}{{{}}}{{{}}}\n",
                tex_escape_arg(&problem.title),
                tex_escape_arg(&problem.problem),
                tex_escape_arg(&problem.primary),
                tex_escape_arg(alias)
            ));
            for file in problem.problem_scripts.iter().chain(problem.movies.iter()) {
                let relative = format!("{}/{}/{}", problem.topic, problem.problem, file);
                if problem.movies.contains(file) {
                    text.push_str(&format!("\\inputfile{{{}}}\n", tex_escape_arg(&relative)));
                } else {
                    text.push_str(&format!(
                        "\\inputscript{{{}}}{{{}}}{{{}}}\n",
                        tex_escape_arg(file),
                        tex_escape_arg(&problem.problem),
                        tex_escape_arg(&relative)
                    ));
                }
            }
            text.push_str("\\endgroup\\newpage\n");
        }
    }
    text.push_str("\\chapter{Solutions}\n");
    for topic in &inventory.topics {
        text.push_str(&format!(
            "\\topic{{{}}}{{{}}}\n",
            tex_escape_arg(&topic.display_name),
            tex_escape_arg(&topic.name)
        ));
        for problem in &topic.problems {
            text.push_str("\\begingroup\n");
            write_figure_definitions(&mut text, problem);
            let alias = unique_alias
                .get(&problem.reference_solution)
                .map(String::as_str)
                .unwrap_or("");
            match problem.solution_state {
                SolutionState::Nonempty => text.push_str(&format!(
                    "\\inputsolution{{{}}}{{{}}}{{{}}}{{{}}}\n",
                    tex_escape_arg(&problem.title),
                    tex_escape_arg(&problem.problem),
                    tex_escape_arg(problem.solution.as_deref().unwrap_or("")),
                    tex_escape_arg(alias)
                )),
                SolutionState::Absent | SolutionState::Placeholder => {
                    let state = if problem.solution_state == SolutionState::Absent {
                        "absent"
                    } else {
                        "placeholder"
                    };
                    text.push_str(&format!(
                        "\\inputnosolution{{{}}}{{{}}}{{{}}}{{{}}}\n",
                        tex_escape_arg(&problem.title),
                        tex_escape_arg(&problem.problem),
                        state,
                        tex_escape_arg(alias)
                    ));
                }
            }
            for file in &problem.solution_scripts {
                let relative = format!("{}/{}/{}", problem.topic, problem.problem, file);
                text.push_str(&format!(
                    "\\inputscript{{{}}}{{{}}}{{{}}}\n",
                    tex_escape_arg(file),
                    tex_escape_arg(&problem.problem),
                    tex_escape_arg(&relative)
                ));
            }
            text.push_str("\\endgroup\\newpage\n");
        }
    }
    text.push_str("\\end{document}\n");
    let header = fs::read(&inventory.header_path).map_err(|e| {
        crate::error::io_error(
            ErrorCode::Io,
            Stage::Generation,
            "cannot read selected TeX header",
            &inventory.header_path,
            e,
        )
    })?;
    let header_text =
        crate::discovery::decode_cp1252(&header, &inventory.header_path, Stage::Generation)?;
    text.insert_str(0, &header_text);
    let (bytes, _, had_errors) = WINDOWS_1252.encode(&text);
    if had_errors {
        return Err(ProblemariumError::new(
            ErrorCode::Encoding,
            Stage::Generation,
            "generated TeX contains characters that cannot be encoded as Windows-1252",
            Some(destination.to_path_buf()),
        ));
    }
    fs::write(destination, bytes.as_ref()).map_err(|e| {
        crate::error::io_error(
            ErrorCode::Io,
            Stage::Generation,
            "cannot write generated TeX driver",
            destination,
            e,
        )
    })
}

fn write_figure_definitions(output: &mut String, problem: &Problem) {
    for (token, filename) in &problem.figures {
        output.push_str(&format!(
            "\\expandafter\\def\\csname pmfig:{}\\endcsname{{{}}}\n",
            token, filename
        ));
    }
}

fn tex_escape_arg(value: &str) -> String {
    let mut escaped = String::new();
    for ch in value.chars() {
        if matches!(ch, '#' | '$' | '%' | '&' | '_' | '{' | '}') {
            escaped.push('\\');
        }
        escaped.push(ch);
    }
    escaped
}

pub(crate) fn write_inventory(
    inventory: &Inventory,
    attachments: &[Attachment],
    destination: &Path,
    source_digest: &str,
) -> Result<(), ProblemariumError> {
    let inputs: Vec<_> = inventory
        .problems()
        .map(|problem| {
            json!({
                "topic": problem.topic,
                "topic_title": problem.topic_title,
                "problem": problem.problem,
                "stem": problem.stem,
                "title": problem.title,
                "primary_filename": problem.primary,
                "solution_filename": problem.solution,
                "source": problem.source_relative,
                "solution": problem.solution_relative,
                "solution_state": problem.solution_state,
                "problem_scripts": problem.problem_scripts,
                "solution_scripts": problem.solution_scripts,
                "movies": problem.movies,
                "figures": problem.figures,
                "references": {
                    "problem": problem.reference_problem,
                    "solution": problem.reference_solution,
                    "problem_aliases": problem.problem_aliases,
                    "solution_aliases": problem.solution_aliases
                }
            })
        })
        .collect();
    let document = json!({
        "schema_version": 1,
        "collection": inventory.collection,
        "topics": inventory.topic_count(),
        "problems": inventory.problem_count(),
        "inputs": inputs,
        "attachments": attachments,
        "reference_namespace": format!("prob:id:<collection>/<topic>/<problem>/<P-or-S>"),
        "alias_policy": inventory.alias_policy,
        "build": {
            "source_sha256": source_digest,
            "generator": "problemarium-rust 2.0.0-dev"
        }
    });
    let bytes = serde_json::to_vec_pretty(&document).map_err(|e| {
        ProblemariumError::new(
            ErrorCode::Io,
            Stage::Generation,
            "cannot serialize inventory JSON",
            Some(destination.to_path_buf()),
        )
        .caused_by(e)
    })?;
    fs::write(destination, bytes).map_err(|e| {
        crate::error::io_error(
            ErrorCode::Io,
            Stage::Generation,
            "cannot write inventory",
            destination,
            e,
        )
    })
}

pub(crate) fn normalize_geometry(book: &Path, output: &Path) -> Result<(), ProblemariumError> {
    let raw = book.join("figure-geometry.raw");
    let header = "scope\ttoken\tactual_filename\toriginal_width\toriginal_totalheight\trender_width\trender_totalheight\tlinewidth\theightlimit\tscaled\toriginal_image_totalheight\trender_image_totalheight\tcaption_totalheight\toriginal_depth\trender_depth\n";
    let bytes = match fs::read(&raw) {
        Ok(bytes) => bytes,
        Err(error) if error.kind() == std::io::ErrorKind::NotFound => {
            if let Some(parent) = output.parent() {
                fs::create_dir_all(parent).map_err(|e| {
                    crate::error::io_error(
                        ErrorCode::Io,
                        Stage::Generation,
                        "cannot create geometry directory",
                        parent,
                        e,
                    )
                })?;
            }
            return fs::write(output, header).map_err(|e| {
                crate::error::io_error(
                    ErrorCode::Io,
                    Stage::Generation,
                    "cannot write empty figure geometry",
                    output,
                    e,
                )
            });
        }
        Err(error) => {
            return Err(crate::error::io_error(
                ErrorCode::Io,
                Stage::Generation,
                "cannot read raw figure geometry",
                &raw,
                error,
            ));
        }
    };
    let text = String::from_utf8(bytes).map_err(|e| {
        ProblemariumError::new(
            ErrorCode::Encoding,
            Stage::Generation,
            "figure geometry is not UTF-8",
            Some(raw.clone()),
        )
        .caused_by(e)
    })?;
    let mut result = header.to_owned();
    for line in text.lines() {
        if !line.starts_with("PMFIG|") {
            continue;
        }
        let fields: Vec<_> = line.trim_end_matches('\r').split('|').collect();
        if fields.len() != 17 || fields[0] != "PMFIG" || fields[16] != "END" {
            return Err(ProblemariumError::new(
                ErrorCode::Render,
                Stage::Rendering,
                "malformed figure geometry record",
                Some(raw.clone()),
            ));
        }
        result.push_str(&fields[1..16].join("\t"));
        result.push('\n');
    }
    if let Some(parent) = output.parent() {
        fs::create_dir_all(parent).map_err(|e| {
            crate::error::io_error(
                ErrorCode::Io,
                Stage::Generation,
                "cannot create geometry directory",
                parent,
                e,
            )
        })?;
    }
    fs::write(output, result).map_err(|e| {
        crate::error::io_error(
            ErrorCode::Io,
            Stage::Generation,
            "cannot write figure geometry",
            output,
            e,
        )
    })?;
    fs::remove_file(&raw).map_err(|e| {
        crate::error::io_error(
            ErrorCode::Io,
            Stage::Generation,
            "cannot remove raw figure geometry",
            &raw,
            e,
        )
    })
}
