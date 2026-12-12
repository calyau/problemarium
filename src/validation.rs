use crate::collection::{Inventory, ValidatedInventory};
use crate::discovery::{read_cp1252_at, tex_uncomment};
use crate::error::{ErrorCode, ProblemariumError, Stage};
use regex::Regex;
use std::collections::{BTreeSet, HashMap};

pub(crate) fn validate(inventory: Inventory) -> Result<ValidatedInventory, ProblemariumError> {
    let mut stable = BTreeSet::new();
    let mut aliases: HashMap<String, Vec<String>> = HashMap::new();
    let mut ids = BTreeSet::new();
    for problem in inventory.problems() {
        if !ids.insert(problem.id.as_str().to_owned()) {
            return Err(ProblemariumError::new(
                ErrorCode::Input,
                Stage::Discovery,
                format!("duplicate logical problem identity {}", problem.id.as_str()),
                Some(problem.source_path.clone()),
            ));
        }
        stable.insert(problem.reference_problem.clone());
        stable.insert(problem.reference_solution.clone());
        aliases
            .entry(problem.title.clone())
            .or_default()
            .push(problem.reference_problem.clone());
        aliases
            .entry(format!("{} Solution", problem.title))
            .or_default()
            .push(problem.reference_solution.clone());
    }
    let expression = Regex::new(r"\\probref\s*\{([^{}]*)\}").map_err(|e| {
        ProblemariumError::new(
            ErrorCode::Input,
            Stage::Discovery,
            "internal problem-reference pattern is invalid",
            None,
        )
        .caused_by(e)
    })?;
    for problem in inventory.problems() {
        let mut paths = vec![problem.source_path.as_path()];
        if let Some(solution) = problem.solution_path.as_deref() {
            paths.push(solution);
        }
        for path in paths {
            let source = read_cp1252_at(
                path,
                &inventory.source_root,
                inventory.source_anchor.as_ref(),
            )?;
            let uncommented = tex_uncomment(&source);
            for captures in expression.captures_iter(&uncommented) {
                let raw = captures.get(1).map_or("", |value| value.as_str());
                let key = raw.split_whitespace().collect::<Vec<_>>().join(" ");
                if stable.contains(&key) {
                    continue;
                }
                match aliases.get(&key) {
                    Some(targets) if targets.len() == 1 => {}
                    Some(_) => {
                        return Err(ProblemariumError::new(
                            ErrorCode::Input,
                            Stage::Discovery,
                            format!(
                                "ambiguous legacy \\probref '{key}'; use a stable id reference"
                            ),
                            Some(path.to_path_buf()),
                        ));
                    }
                    None => {
                        return Err(ProblemariumError::new(
                            ErrorCode::Input,
                            Stage::Discovery,
                            format!("unresolved \\probref '{key}'"),
                            Some(path.to_path_buf()),
                        ));
                    }
                }
            }
        }
    }
    Ok(ValidatedInventory::new(inventory))
}
