use serde::Serialize;
use std::collections::BTreeMap;
use std::path::PathBuf;

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize)]
#[serde(rename_all = "snake_case")]
pub enum SolutionState {
    Absent,
    Placeholder,
    Nonempty,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize)]
#[serde(rename_all = "snake_case")]
pub enum AttachmentRole {
    Problem,
    Solution,
}

#[derive(Debug, Clone, PartialEq, Eq, PartialOrd, Ord, Hash, Serialize)]
#[serde(transparent)]
pub struct ProblemId(String);

impl ProblemId {
    pub(crate) fn new(value: String) -> Self {
        Self(value)
    }

    pub fn as_str(&self) -> &str {
        &self.0
    }
}

impl Problem {
    pub fn id(&self) -> &ProblemId {
        &self.id
    }
    pub fn topic(&self) -> &str {
        &self.topic
    }
    pub fn problem(&self) -> &str {
        &self.problem
    }
    pub fn source_path(&self) -> &std::path::Path {
        &self.source_path
    }
}

#[derive(Debug, Clone, Serialize)]
pub struct Topic {
    pub(crate) name: String,
    pub(crate) display_name: String,
    pub(crate) problems: Vec<Problem>,
}

#[derive(Debug, Clone, Serialize)]
pub struct Problem {
    pub(crate) id: ProblemId,
    pub(crate) topic: String,
    pub(crate) topic_title: String,
    pub(crate) topic_order: String,
    pub(crate) topic_name: String,
    pub(crate) problem_order: String,
    pub(crate) problem: String,
    pub(crate) stem: String,
    pub(crate) title: String,
    pub(crate) primary: String,
    pub(crate) solution: Option<String>,
    pub(crate) solution_state: SolutionState,
    pub(crate) problem_scripts: Vec<String>,
    pub(crate) solution_scripts: Vec<String>,
    pub(crate) movies: Vec<String>,
    pub(crate) figures: BTreeMap<String, String>,
    pub(crate) source_path: PathBuf,
    pub(crate) solution_path: Option<PathBuf>,
    pub(crate) source_relative: String,
    pub(crate) solution_relative: Option<String>,
    pub(crate) reference_problem: String,
    pub(crate) reference_solution: String,
    pub(crate) problem_aliases: Vec<String>,
    pub(crate) solution_aliases: Vec<String>,
}

#[derive(Debug, Clone, Serialize)]
pub struct Inventory {
    pub(crate) collection: String,
    pub(crate) reference_namespace: String,
    pub(crate) alias_policy: String,
    pub(crate) topics: Vec<Topic>,
    pub(crate) source_root: PathBuf,
    pub(crate) collection_root: PathBuf,
    pub(crate) template_root: PathBuf,
    pub(crate) header_path: PathBuf,
    pub(crate) placeholder_path: PathBuf,
    #[serde(skip)]
    pub(crate) source_anchor: Option<crate::directory::Directory>,
}

impl Inventory {
    pub fn collection(&self) -> &str {
        &self.collection
    }
    pub fn topic_count(&self) -> usize {
        self.topics.len()
    }

    pub fn problem_count(&self) -> usize {
        self.topics.iter().map(|topic| topic.problems.len()).sum()
    }

    pub fn problems(&self) -> impl Iterator<Item = &Problem> {
        self.topics.iter().flat_map(|topic| topic.problems.iter())
    }
}

#[derive(Debug, Clone, PartialEq, Eq, Serialize)]
pub struct Attachment {
    pub(crate) source: String,
    pub(crate) destination: String,
    pub(crate) filename: String,
    pub(crate) role: AttachmentRole,
    pub(crate) sha256: String,
}

#[derive(Debug, Clone)]
pub struct ValidatedInventory(Inventory);

impl ValidatedInventory {
    pub(crate) fn new(inventory: Inventory) -> Self {
        Self(inventory)
    }

    pub fn inventory(&self) -> &Inventory {
        &self.0
    }

    pub(crate) fn into_inner(self) -> Inventory {
        self.0
    }
}
