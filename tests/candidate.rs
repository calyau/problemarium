#![forbid(unsafe_code)]
#![allow(clippy::unwrap_used)]

use problemarium::{
    BuildRequest, Cancellation, ConfigOverrides, ConfigRequest, build, check, discover,
    load_config, validate,
};
use serde_json::Value;
use sha2::{Digest, Sha256};
use std::collections::BTreeMap;
use std::fs;
use std::io::Write;
use std::path::{Path, PathBuf};
use std::process::{Command, Stdio};

const FC63: &str = "fc63ef9fc03a65a6cf740666341f5c5db5be926f";

fn repo() -> PathBuf {
    PathBuf::from(env!("CARGO_MANIFEST_DIR"))
}

fn load_profile(root: &Path, profile: &str, explicit: Option<PathBuf>) -> problemarium::Config {
    let mut request = ConfigRequest::new(root.to_path_buf(), std::env::current_dir().unwrap());
    request.collection = profile.to_owned();
    request.explicit_config = explicit;
    load_config(&request).unwrap()
}

fn load_profile_with_tex(root: &Path, profile: &str, pdflatex: String) -> problemarium::Config {
    let mut request = ConfigRequest::new(root.to_path_buf(), std::env::current_dir().unwrap());
    request.collection = profile.to_owned();
    request.overrides = ConfigOverrides {
        pdflatex: Some(pdflatex),
    };
    load_config(&request).unwrap()
}

fn candidate_fixture() -> (tempfile::TempDir, PathBuf) {
    let temp = tempfile::tempdir().unwrap();
    let root = temp.path().to_path_buf();
    fs::create_dir_all(root.join("ProblemsNew")).unwrap();
    fs::create_dir_all(root.join("books/staged")).unwrap();
    for name in ["ArchiveNewHeader.tex", "nosolution.tex"] {
        fs::copy(
            repo().join("books/staged").join(name),
            root.join("books/staged").join(name),
        )
        .unwrap();
    }
    (temp, root)
}

fn write_problem(root: &Path, topic: &str, directory: &str, stem: &str, title: &str, body: &str) {
    let problem = root.join("ProblemsNew").join(topic).join(directory);
    fs::create_dir_all(&problem).unwrap();
    fs::write(
        problem.join(format!("{stem}.tex")),
        format!("%{title}\n{body}\n"),
    )
    .unwrap();
}

fn executable(path: &Path, script: &str) {
    fs::write(path, script).unwrap();
    #[cfg(unix)]
    {
        use std::os::unix::fs::PermissionsExt;
        fs::set_permissions(path, fs::Permissions::from_mode(0o755)).unwrap();
    }
}

fn cli_check(
    root: &Path,
    collection: &str,
    config: Option<&Path>,
    pdflatex: Option<&Path>,
    call_marker: Option<&Path>,
) -> std::process::Output {
    let mut command = Command::new(env!("CARGO_BIN_EXE_problemarium"));
    command
        .args([
            "--format=json",
            "check",
            "--collection",
            collection,
            "--source-root",
        ])
        .arg(root);
    if let Some(config) = config {
        command.arg("--config").arg(config);
    }
    if let Some(pdflatex) = pdflatex {
        command.arg("--pdflatex").arg(pdflatex);
    }
    if let Some(marker) = call_marker {
        command.env("CALL_MARKER", marker);
    }
    command.output().unwrap()
}

fn cli_generate_only(
    root: &Path,
    collection: &str,
    config: Option<&Path>,
    output: &Path,
) -> std::process::Output {
    let mut command = Command::new(env!("CARGO_BIN_EXE_problemarium"));
    command
        .args([
            "--format=json",
            "build",
            "--collection",
            collection,
            "--source-root",
        ])
        .arg(root)
        .arg("--output")
        .arg(output)
        .arg("--generate-only");
    if let Some(config) = config {
        command.arg("--config").arg(config);
    }
    command.output().unwrap()
}

fn json_document(output: &std::process::Output) -> Value {
    serde_json::from_slice(&output.stdout).unwrap()
}

fn readiness_tools() -> (tempfile::TempDir, PathBuf) {
    let tools = tempfile::tempdir().unwrap();
    let pdflatex = tools.path().join("pdflatex");
    let kpsewhich = tools.path().join("kpsewhich");
    executable(
        &pdflatex,
        "#!/bin/sh\nprintf x >> \"$CALL_MARKER\"\nif [ \"$1\" = \"--version\" ]; then printf 'pdfTeX fixture 1.0\\n'; exit 0; fi\nexit 0\n",
    );
    executable(&kpsewhich, "#!/bin/sh\nprintf '/fixture/%s\\n' \"$1\"\n");
    (tools, pdflatex)
}

fn generate(root: &Path, profile: &str, explicit_config: Option<PathBuf>, output: &Path) -> Value {
    let effective = load_profile(root, profile, explicit_config);
    let result = build(
        &BuildRequest {
            config: effective,
            output: output.to_path_buf(),
            generate_only: true,
        },
        &Cancellation::new(),
    )
    .unwrap();
    assert!(!result.rendered);
    assert!(result.problems > 0);
    serde_json::from_slice(&fs::read(output.join("inventory.json")).unwrap()).unwrap()
}

fn source_census(root: &Path) -> BTreeMap<String, (u32, u128, u64, String)> {
    fn visit(root: &Path, path: &Path, entries: &mut BTreeMap<String, (u32, u128, u64, String)>) {
        for entry in fs::read_dir(path).unwrap() {
            let entry = entry.unwrap();
            let path = entry.path();
            let metadata = fs::symlink_metadata(&path).unwrap();
            #[cfg(unix)]
            let mode = {
                use std::os::unix::fs::PermissionsExt;
                metadata.permissions().mode()
            };
            #[cfg(not(unix))]
            let mode = 0;
            let modified = metadata
                .modified()
                .unwrap()
                .duration_since(std::time::UNIX_EPOCH)
                .unwrap()
                .as_nanos();
            let relative = path
                .strip_prefix(root)
                .unwrap()
                .to_string_lossy()
                .into_owned();
            if metadata.is_dir() {
                entries.insert(relative, (mode, modified, 0, "directory".to_owned()));
                visit(root, &path, entries);
            } else if metadata.is_file() {
                let bytes = fs::read(&path).unwrap();
                entries.insert(
                    relative,
                    (
                        mode,
                        modified,
                        bytes.len() as u64,
                        format!("{:x}", Sha256::digest(bytes)),
                    ),
                );
            } else if metadata.file_type().is_symlink() {
                entries.insert(
                    relative,
                    (
                        mode,
                        modified,
                        0,
                        format!("symlink:{}", fs::read_link(path).unwrap().display()),
                    ),
                );
            }
        }
    }
    let mut entries = BTreeMap::new();
    visit(root, root, &mut entries);
    entries
}

fn run(mut command: Command, label: &str) -> Vec<u8> {
    let result = command
        .output()
        .unwrap_or_else(|error| panic!("{label}: {error}"));
    assert!(
        result.status.success(),
        "{label}: {}",
        String::from_utf8_lossy(&result.stderr)
    );
    result.stdout
}

fn archive_reference(root: &Path, destination: &Path) {
    let archive = run(
        {
            let mut command = Command::new("git");
            command
                .current_dir(root)
                .args(["archive", "--format=tar", FC63]);
            command
        },
        "git archive fc63ef9 reference",
    );
    let mut tar = Command::new("tar")
        .args(["-x", "-C"])
        .arg(destination)
        .stdin(Stdio::piped())
        .spawn()
        .expect("tar is required to extract the archived fc63 reference");
    tar.stdin.take().unwrap().write_all(&archive).unwrap();
    assert!(tar.wait().unwrap().success(), "tar extracts fc63 reference");
}

fn tool(name: &str, args: &[&str]) -> Vec<u8> {
    let mut command = Command::new(name);
    command.args(args);
    run(command, &format!("{name} {}", args.join(" ")))
}

fn page_count(pdf: &Path) -> usize {
    let text = String::from_utf8(tool("pdfinfo", &[pdf.to_str().unwrap()])).unwrap();
    text.lines()
        .find(|line| line.starts_with("Pages:"))
        .unwrap()
        .split_whitespace()
        .last()
        .unwrap()
        .parse()
        .unwrap()
}

fn extract_text(pdf: &Path) -> Vec<u8> {
    let mut command = Command::new("pdftotext");
    command.args(["-layout"]).arg(pdf).arg("-");
    run(command, "pdftotext full candidate book")
}

fn pdf_hrefs(pdf: &Path) -> Vec<String> {
    let mut command = Command::new("pdftohtml");
    command.args(["-xml", "-stdout"]).arg(pdf);
    let html = String::from_utf8(run(command, "pdftohtml candidate URI actions")).unwrap();
    let mut hrefs: Vec<_> = html
        .split("href=\"")
        .skip(1)
        .filter_map(|part| part.split_once('"').map(|(href, _)| href.to_owned()))
        .collect();
    hrefs.sort();
    hrefs
}

#[test]
fn staged_defaults_build_candidate_without_tex_and_record_selected_policy() {
    let root = repo();
    let before_collection = source_census(&root.join("ProblemsNew"));
    let before_templates = source_census(&root.join("books/staged"));
    let temp = tempfile::tempdir().unwrap();
    let output = temp.path().join("candidate");
    let inventory = generate(&root, "staged", None, &output);
    assert_eq!(inventory["collection"], "ProblemsNew");
    assert_eq!(inventory["topics"], 1);
    assert_eq!(inventory["problems"], 1);
    assert_eq!(inventory["inputs"][0]["topic"], "New");
    assert_eq!(inventory["inputs"][0]["problem"], "014-R13");
    assert_eq!(inventory["inputs"][0]["stem"], "R13");
    assert_eq!(inventory["inputs"][0]["solution_state"], "placeholder");
    assert_eq!(
        inventory["inputs"][0]["figures"].as_object().unwrap().len(),
        1
    );
    assert_eq!(inventory["attachments"].as_array().unwrap().len(), 0);
    assert!(output.join("archivenew/ArchiveNew.tex").is_file());
    assert!(!output.join("archivenew/ArchiveNew.pdf").exists());
    let record: Value =
        serde_json::from_slice(&fs::read(output.join("build-record.json")).unwrap()).unwrap();
    assert_eq!(record["effective_config"]["collection"], "staged");
    assert_eq!(
        record["effective_config"]["collection_settings"]["validate_order_identifiers"],
        false
    );
    assert_eq!(
        record["effective_config"]["collection_settings"]["identity_namespace"],
        "ProblemsNew"
    );
    assert_eq!(
        before_collection,
        source_census(&root.join("ProblemsNew")),
        "candidate sources are preserved"
    );
    assert_eq!(
        before_templates,
        source_census(&root.join("books/staged")),
        "selected templates are preserved"
    );
    let cli_output = temp.path().join("cli-generate-only");
    let cli = Command::new(env!("CARGO_BIN_EXE_problemarium"))
        .args([
            "--format=json",
            "build",
            "--collection",
            "staged",
            "--source-root",
        ])
        .arg(&root)
        .args(["--output"])
        .arg(&cli_output)
        .arg("--generate-only")
        .output()
        .unwrap();
    assert!(
        cli.status.success(),
        "{}",
        String::from_utf8_lossy(&cli.stderr)
    );
    let cli_document: Value = serde_json::from_slice(&cli.stdout).unwrap();
    assert_eq!(cli_document["collection"], "staged");
    assert_eq!(cli_document["rendered"], false);
    assert!(!cli_output.join("archivenew/ArchiveNew.pdf").exists());

    let (_fixture, main_root) = problemarium_test_fixture();
    let main_output = temp.path().join("main");
    generate(&main_root, "main", None, &main_output);
    let main_record: Value =
        serde_json::from_slice(&fs::read(main_output.join("build-record.json")).unwrap()).unwrap();
    assert_eq!(
        main_record["effective_config"]["collection_settings"]["validate_order_identifiers"],
        true
    );

    let override_config = temp.path().join("staged-main-identifiers.toml");
    fs::write(
        &override_config,
        "[collections.staged]\nvalidate_order_identifiers = true\n",
    )
    .unwrap();
    let override_output = temp.path().join("staged-override");
    generate(&root, "staged", Some(override_config), &override_output);
    let override_record: Value =
        serde_json::from_slice(&fs::read(override_output.join("build-record.json")).unwrap())
            .unwrap();
    assert_eq!(
        override_record["effective_config"]["collection_settings"]["validate_order_identifiers"],
        true
    );
}

fn problemarium_test_fixture() -> (tempfile::TempDir, PathBuf) {
    let temp = tempfile::tempdir().unwrap();
    let root = temp.path().to_path_buf();
    for path in [
        "Problems/01-1st-Order-Systems/001-First-Order",
        "Problems/10-Differential-Equations/001-diff-eq-1",
        "books/main",
    ] {
        fs::create_dir_all(root.join(path)).unwrap();
    }
    for (relative, text) in [
        (
            "Problems/01-1st-Order-Systems/001-First-Order/First-Order.tex",
            "%First order\n",
        ),
        (
            "Problems/10-Differential-Equations/001-diff-eq-1/diff-eq-1.tex",
            "%Differential equations\n",
        ),
    ] {
        fs::write(root.join(relative), text).unwrap();
    }
    fs::copy(
        repo().join("books/main/ArchiveHeader.tex"),
        root.join("books/main/ArchiveHeader.tex"),
    )
    .unwrap();
    fs::copy(
        repo().join("books/main/nosolution.tex"),
        root.join("books/main/nosolution.tex"),
    )
    .unwrap();
    (temp, root)
}

#[test]
fn staged_order_policy_accepts_non_numeric_paths_and_true_override_rejects_duplicate_captures() {
    let (_temp, root) = candidate_fixture();
    write_problem(
        &root,
        "Higher-Order-Systems",
        "Alpha",
        "Alpha",
        "Shared",
        r"\probref{id:ProblemsNew/Other-Topic/Solo/P}",
    );
    write_problem(
        &root,
        "Higher-Order-Systems",
        "1abcOne",
        "One",
        "Shared",
        "\\fig{plot}",
    );
    write_problem(
        &root,
        "Higher-Order-Systems",
        "1abcTwo",
        "Two",
        "Second",
        "\\begin{solution}answer\\end{solution}",
    );
    write_problem(
        &root,
        "Higher-Order-Systems",
        "1abcPlace",
        "Place",
        "Placeholder",
        "",
    );
    write_problem(&root, "Higher-Order-Systems", "1", "", "Short stem", "");
    write_problem(
        &root,
        "Other-Topic",
        "Solo",
        "Solo",
        "Solo",
        r"\probref{Second}",
    );
    fs::write(
        root.join("ProblemsNew/Higher-Order-Systems/1abcPlace/Place-Solution.tex"),
        "The solution for this problem is not available.\n",
    )
    .unwrap();
    fs::write(
        root.join("ProblemsNew/Higher-Order-Systems/1abcTwo/Two-Solution.tex"),
        "\\begin{solution}answer\\end{solution}\n",
    )
    .unwrap();
    fs::write(
        root.join("ProblemsNew/Higher-Order-Systems/1abcOne/plot.pdf"),
        b"%PDF fixture figure\n",
    )
    .unwrap();
    fs::write(
        root.join("ProblemsNew/Higher-Order-Systems/1abcOne/problem.m"),
        b"% problem\n",
    )
    .unwrap();
    fs::write(
        root.join("ProblemsNew/Higher-Order-Systems/1abcOne/answerSol.m"),
        b"% solution\n",
    )
    .unwrap();
    fs::write(
        root.join("ProblemsNew/Higher-Order-Systems/1abcOne/movie.mov"),
        b"movie bytes",
    )
    .unwrap();
    let output_parent = tempfile::tempdir().unwrap();
    let inventory = generate(
        &root,
        "staged",
        None,
        &output_parent.path().join("generated"),
    );
    let inputs = inventory["inputs"].as_array().unwrap();
    assert_eq!(inventory["topics"], 2);
    assert_eq!(inputs.len(), 6);
    let by_problem: BTreeMap<_, _> = inputs
        .iter()
        .map(|problem| (problem["problem"].as_str().unwrap(), problem))
        .collect();
    assert_eq!(by_problem["Alpha"]["topic_title"], "Higher Order Systems");
    assert_eq!(by_problem["Alpha"]["stem"], "Alpha");
    assert_eq!(by_problem["Alpha"]["solution_state"], "absent");
    assert_eq!(by_problem["1abcOne"]["stem"], "One");
    assert_eq!(by_problem["1abcOne"]["solution_state"], "absent");
    assert_eq!(by_problem["1abcTwo"]["stem"], "Two");
    assert_eq!(by_problem["1abcTwo"]["solution_state"], "nonempty");
    assert_eq!(by_problem["1abcPlace"]["solution_state"], "placeholder");
    assert_eq!(by_problem["1"]["stem"], "");
    assert_eq!(by_problem["1"]["primary_filename"], ".tex");
    assert_eq!(by_problem["Alpha"]["topic"], "Higher-Order-Systems");
    assert_eq!(by_problem["Solo"]["topic"], "Other-Topic");
    assert_eq!(by_problem["Solo"]["topic_title"], "Other Topic");
    assert_eq!(
        by_problem["1abcTwo"]["references"]["problem_aliases"],
        serde_json::json!(["Second"]),
        "a unique legacy alias remains available across unprefixed topics"
    );
    let exported = inventory["attachments"].as_array().unwrap();
    assert_eq!(exported.len(), 3);
    assert_eq!(exported[0]["filename"], "problem.m");
    assert_eq!(exported[0]["role"], "problem");
    assert_eq!(exported[1]["filename"], "answerSol.m");
    assert_eq!(exported[1]["role"], "solution");
    assert_eq!(exported[2]["filename"], "movie.mov");
    assert_eq!(exported[2]["role"], "problem");
    for attachment in exported {
        let destination = attachment["destination"].as_str().unwrap();
        let bytes = fs::read(output_parent.path().join("generated").join(destination)).unwrap();
        assert_eq!(format!("{:x}", Sha256::digest(bytes)), attachment["sha256"]);
        assert_eq!(
            fs::read(output_parent.path().join("generated").join(destination)).unwrap(),
            fs::read(root.join(attachment["source"].as_str().unwrap())).unwrap(),
            "export bytes match their selected source"
        );
    }
    let shared_title: Vec<_> = inputs
        .iter()
        .filter(|problem| problem["title"] == "Shared")
        .collect();
    assert_eq!(shared_title.len(), 2);
    assert!(shared_title.iter().all(|problem| {
        problem["references"]["problem_aliases"]
            .as_array()
            .unwrap()
            .is_empty()
    }));
    let solo_path = root.join("ProblemsNew/Other-Topic/Solo/Solo.tex");
    let solo_before = fs::read(&solo_path).unwrap();
    fs::write(&solo_path, "%Solo\n\\probref{Shared}\n").unwrap();
    let mut ambiguous_request = ConfigRequest::new(root.clone(), std::env::current_dir().unwrap());
    ambiguous_request.collection = "staged".to_owned();
    let ambiguous =
        validate(discover(&load_config(&ambiguous_request).unwrap()).unwrap()).unwrap_err();
    assert_eq!(ambiguous.code, problemarium::ErrorCode::Input);
    assert!(ambiguous.message.contains("ambiguous legacy"));
    fs::write(&solo_path, solo_before).unwrap();
    let before = source_census(&root.join("ProblemsNew"));

    let output_config = root.join("output-overrides.toml");
    fs::write(
        &output_config,
        "[output]\nbook_dir='candidate-book'\ndriver='candidate-book/Candidate.tex'\npdf='candidate-book/Candidate.pdf'\ninventory='catalog.json'\ndownloads='candidate-book/Auxfiles/{topic}/{problem}/{filename}'\ngeometry='candidate-book/geometry.tsv'\n",
    )
    .unwrap();
    let custom_output = output_parent.path().join("custom-output");
    let custom_config = load_profile(&root, "staged", Some(output_config));
    build(
        &BuildRequest {
            config: custom_config,
            output: custom_output.clone(),
            generate_only: true,
        },
        &Cancellation::new(),
    )
    .unwrap();
    assert!(custom_output.join("candidate-book/Candidate.tex").is_file());
    assert!(custom_output.join("catalog.json").is_file());
    assert_eq!(before, source_census(&root.join("ProblemsNew")));

    let override_config = root.join("strict-staged.toml");
    fs::write(
        &override_config,
        "[collections.staged]\nvalidate_order_identifiers = true\n",
    )
    .unwrap();
    let mut request = ConfigRequest::new(root.clone(), std::env::current_dir().unwrap());
    request.collection = "staged".into();
    request.explicit_config = Some(override_config);
    let error = discover(&load_config(&request).unwrap()).unwrap_err();
    assert_eq!(error.code, problemarium::ErrorCode::Input);
    assert!(error.message.contains("duplicate problem identifier"));
}

#[test]
fn staged_check_is_read_only_and_candidate_templates_fall_back_only_when_absent() {
    let (_temp, root) = candidate_fixture();
    write_problem(&root, "Higher-Order-Systems", "Alpha", "Alpha", "Alpha", "");
    let before = source_census(&root.join("ProblemsNew"));
    let tools = tempfile::tempdir().unwrap();
    let texbin = tools.path().join("texbin");
    fs::create_dir(&texbin).unwrap();
    executable(
        &texbin.join("pdflatex"),
        "#!/bin/sh\nif [ \"$1\" = \"--version\" ]; then printf 'pdfTeX fixture 1.0\\n'; exit 0; fi\nexit 9\n",
    );
    executable(
        &texbin.join("kpsewhich"),
        "#!/bin/sh\nprintf '/fixture/%s\\n' \"$1\"\n",
    );
    let config = load_profile_with_tex(
        &root,
        "staged",
        texbin.join("pdflatex").to_string_lossy().into_owned(),
    );
    let result = check(&config, &Cancellation::new()).unwrap();
    assert_eq!(result.collection, "staged");
    assert_eq!(result.counts.problems, 1);
    assert_eq!(result.tex_version, "pdfTeX fixture 1.0");
    assert_eq!(result.packages.len(), 7);
    let cli = Command::new(env!("CARGO_BIN_EXE_problemarium"))
        .args([
            "--format=json",
            "check",
            "--collection",
            "staged",
            "--source-root",
        ])
        .arg(&root)
        .args(["--pdflatex"])
        .arg(texbin.join("pdflatex"))
        .output()
        .unwrap();
    assert!(
        cli.status.success(),
        "{}",
        String::from_utf8_lossy(&cli.stderr)
    );
    let document: Value = serde_json::from_slice(&cli.stdout).unwrap();
    assert_eq!(document["operation"], "check");
    assert_eq!(document["collection"], "staged");
    assert_eq!(document["ready"], true);
    assert_eq!(document["output"], Value::Null);
    assert_eq!(before, source_census(&root.join("ProblemsNew")));
    assert_eq!(
        fs::read_dir(tools.path()).unwrap().count(),
        1,
        "check creates no output workspace"
    );

    let fallback = root.join("archivenew");
    fs::create_dir(&fallback).unwrap();
    for name in ["ArchiveNewHeader.tex", "nosolution.tex"] {
        fs::copy(root.join("books/staged").join(name), fallback.join(name)).unwrap();
    }
    fs::remove_dir_all(root.join("books/staged")).unwrap();
    let config = load_profile(&root, "staged", None);
    assert!(config.template_root().ends_with("archivenew"));

    let (_temp, incomplete) = candidate_fixture();
    write_problem(&incomplete, "Topic", "Problem", "Problem", "Problem", "");
    fs::create_dir(incomplete.join("archivenew")).unwrap();
    for name in ["ArchiveNewHeader.tex", "nosolution.tex"] {
        fs::copy(
            incomplete.join("books/staged").join(name),
            incomplete.join("archivenew").join(name),
        )
        .unwrap();
    }
    fs::remove_file(incomplete.join("books/staged/nosolution.tex")).unwrap();
    let mut request = ConfigRequest::new(incomplete.clone(), std::env::current_dir().unwrap());
    request.collection = "staged".to_owned();
    let error = load_config(&request).unwrap_err();
    assert_eq!(error.code, problemarium::ErrorCode::Input);
    assert!(error.message.contains("incomplete"));

    #[cfg(unix)]
    {
        use std::os::unix::fs::symlink;
        let (_temp, linked) = candidate_fixture();
        write_problem(&linked, "Topic", "Problem", "Problem", "Problem", "");
        let outside = tempfile::tempdir().unwrap();
        fs::create_dir_all(outside.path().join("staged")).unwrap();
        for name in ["ArchiveNewHeader.tex", "nosolution.tex"] {
            fs::copy(
                linked.join("books/staged").join(name),
                outside.path().join("staged").join(name),
            )
            .unwrap();
        }
        fs::remove_dir_all(linked.join("books")).unwrap();
        symlink(outside.path(), linked.join("books")).unwrap();
        let mut request = ConfigRequest::new(linked, std::env::current_dir().unwrap());
        request.collection = "staged".to_owned();
        let error = load_config(&request).unwrap_err();
        assert_eq!(error.code, problemarium::ErrorCode::Input);
    }
}

#[test]
fn partial_overrides_for_unselected_shipped_profiles_remain_valid_and_strict() {
    let disabled_staged = "[collections.staged]\nenabled = false\n";
    let (tools, pdflatex) = readiness_tools();
    let marker = tools.path().join("pdflatex-calls");

    for explicit in [false, true] {
        let (_fixture, root) = problemarium_test_fixture();
        let explicit_dir = tempfile::tempdir().unwrap();
        let config = if explicit {
            let path = explicit_dir.path().join("partial.toml");
            fs::write(&path, disabled_staged).unwrap();
            Some(path)
        } else {
            fs::write(root.join("problemarium.toml"), disabled_staged).unwrap();
            None
        };
        let before = source_census(&root);
        fs::remove_file(&marker).ok();

        let check = cli_check(
            &root,
            "main",
            config.as_deref(),
            Some(&pdflatex),
            Some(&marker),
        );
        assert!(
            check.status.success(),
            "stdout={} stderr={}",
            String::from_utf8_lossy(&check.stdout),
            String::from_utf8_lossy(&check.stderr)
        );
        let checked = json_document(&check);
        assert_eq!(checked["operation"], "check");
        assert_eq!(checked["collection"], "main");
        assert_eq!(checked["ready"], true);
        assert!(checked["output"].is_null());
        assert!(marker.is_file(), "readiness queries selected TeX tools");

        let output = explicit_dir.path().join("main-output");
        let build = cli_generate_only(&root, "main", config.as_deref(), &output);
        assert!(
            build.status.success(),
            "{}",
            String::from_utf8_lossy(&build.stderr)
        );
        let built = json_document(&build);
        assert_eq!(built["collection"], "main");
        assert_eq!(built["rendered"], false);
        assert!(output.join("archive/Archive.tex").is_file());
        assert!(!output.join("archive/Archive.pdf").exists());
        assert!(!output.join("archivenew").exists());
        let record: Value =
            serde_json::from_slice(&fs::read(output.join("build-record.json")).unwrap()).unwrap();
        assert_eq!(record["effective_config"]["output"]["book_dir"], "archive");
        assert_eq!(
            record["effective_config"]["output"]["driver"],
            "archive/Archive.tex"
        );
        assert_eq!(before, source_census(&root));
        assert!(!root.join("ProblemsNew").exists());
        assert!(!root.join("books/staged").exists());
    }

    let (_candidate_fixture, staged_root) = candidate_fixture();
    fs::write(staged_root.join("problemarium.toml"), disabled_staged).unwrap();
    write_problem(&staged_root, "Topic", "Problem", "Problem", "Problem", "");
    let staged_before = source_census(&staged_root);
    fs::remove_file(&marker).ok();
    let disabled = cli_check(&staged_root, "staged", None, Some(&pdflatex), Some(&marker));
    assert_eq!(disabled.status.code(), Some(1));
    let disabled_doc = json_document(&disabled);
    assert_eq!(disabled_doc["operation"], "check");
    assert_eq!(disabled_doc["diagnostic"]["code"], "E_INPUT");
    assert!(
        disabled_doc["diagnostic"]["message"]
            .as_str()
            .unwrap()
            .contains("disabled")
    );
    assert!(disabled_doc["output"].is_null());
    assert!(
        !marker.exists(),
        "disabled profile fails before TeX queries"
    );
    assert_eq!(staged_before, source_census(&staged_root));

    let reenable_dir = tempfile::tempdir().unwrap();
    let reenable = reenable_dir.path().join("reenable.toml");
    fs::write(&reenable, "[collections.staged]\nenabled = true\n").unwrap();
    let enabled = cli_check(
        &staged_root,
        "staged",
        Some(&reenable),
        Some(&pdflatex),
        Some(&marker),
    );
    assert!(
        enabled.status.success(),
        "{}",
        String::from_utf8_lossy(&enabled.stderr)
    );
    assert_eq!(json_document(&enabled)["ready"], true);
    let staged_output = reenable_dir.path().join("staged-output");
    let staged_build = cli_generate_only(&staged_root, "staged", Some(&reenable), &staged_output);
    assert!(
        staged_build.status.success(),
        "{}",
        String::from_utf8_lossy(&staged_build.stderr)
    );
    assert!(staged_output.join("archivenew/ArchiveNew.tex").is_file());

    let (_staged_fixture, staged_only_root) = candidate_fixture();
    write_problem(
        &staged_only_root,
        "Topic",
        "Problem",
        "Problem",
        "Problem",
        "",
    );
    let disable_main_dir = tempfile::tempdir().unwrap();
    let disable_main = disable_main_dir.path().join("disable-main.toml");
    fs::write(&disable_main, "[collections.main]\nenabled = false\n").unwrap();
    let staged_works = cli_check(
        &staged_only_root,
        "staged",
        Some(&disable_main),
        Some(&pdflatex),
        Some(&marker),
    );
    assert!(
        staged_works.status.success(),
        "stdout={} stderr={}",
        String::from_utf8_lossy(&staged_works.stdout),
        String::from_utf8_lossy(&staged_works.stderr)
    );
    assert_eq!(json_document(&staged_works)["ready"], true);
    let output = disable_main_dir.path().join("staged-output");
    let staged_build = cli_generate_only(&staged_only_root, "staged", Some(&disable_main), &output);
    assert!(
        staged_build.status.success(),
        "{}",
        String::from_utf8_lossy(&staged_build.stderr)
    );
    let staged_record: Value =
        serde_json::from_slice(&fs::read(output.join("build-record.json")).unwrap()).unwrap();
    assert_eq!(
        staged_record["effective_config"]["output"]["book_dir"],
        "archivenew"
    );
    assert!(output.join("archivenew/ArchiveNew.tex").is_file());

    let unknown_dir = tempfile::tempdir().unwrap();
    let unknown = unknown_dir.path().join("unknown-unused-profile.toml");
    fs::write(
        &unknown,
        "[collections.staged]\nenabled = false\nnot_a_collection_field = true\n",
    )
    .unwrap();
    let (_main_fixture, main_root) = problemarium_test_fixture();
    let strict = cli_check(&main_root, "main", Some(&unknown), None, None);
    assert_eq!(strict.status.code(), Some(1));
    assert_eq!(json_document(&strict)["diagnostic"]["code"], "E_CONFIG");
}

#[test]
fn main_profile_still_rejects_duplicate_numeric_problem_identifiers() {
    let (_temp, root) = problemarium_test_fixture();
    let duplicate = root.join("Problems/01-1st-Order-Systems/001-Second");
    fs::create_dir_all(&duplicate).unwrap();
    fs::write(duplicate.join("Second.tex"), "%Second\n").unwrap();
    let mut request = ConfigRequest::new(root.clone(), std::env::current_dir().unwrap());
    request.collection = "main".to_owned();
    let error = discover(&load_config(&request).unwrap()).unwrap_err();
    assert_eq!(error.code, problemarium::ErrorCode::Input);
    assert!(error.message.contains("duplicate problem identifier"));

    let legacy_config = root.join("legacy-custom-profile.toml");
    fs::write(
        &legacy_config,
        r#"
[collections.legacy]
enabled = true
root = "Problems"
identity_namespace = "Problems"
directory_pattern = "^(?P<topic>(?P<topic_order>[0-9]{2})-(?P<topic_name>[^/]+))/(?P<problem>(?P<problem_order>[0-9]{3})-(?P<stem>[^/]+))$"
exclude_directory_pattern = '(^|/)(\.[^/]*|x[^/]*)(/|$)'
primary_template = "{stem}.tex"
solution_template = "{stem}-Solution.tex"
encoding = "windows-1252"
script_extensions = ["m"]
movie_extensions = ["mov"]
exclude_attachment_pattern = "(?i)^x"
solution_script_pattern = '(?i)sol\.m$'
template_dirs = ["books/main"]
header = "ArchiveHeader.tex"
placeholder = "nosolution.tex"

[collections.legacy.topic_display]
remove_order_prefix = true
hyphens_to_spaces = true
"#,
    )
    .unwrap();
    let mut request = ConfigRequest::new(root, std::env::current_dir().unwrap());
    request.collection = "legacy".to_owned();
    request.explicit_config = Some(legacy_config);
    let error = discover(&load_config(&request).unwrap()).unwrap_err();
    assert_eq!(error.code, problemarium::ErrorCode::Input);
    assert!(error.message.contains("duplicate problem identifier"));
}

#[test]
fn fresh_fc63_candidate_perl_and_rust_builds_match_real_pdf() {
    let checkout = repo();
    let before_collection = source_census(&checkout.join("ProblemsNew"));
    let before_templates = source_census(&checkout.join("books/staged"));
    let work = tempfile::tempdir().unwrap();
    let reference = work.path().join("fc63");
    fs::create_dir(&reference).unwrap();
    archive_reference(&checkout, &reference);
    let reference_before_collection = source_census(&reference.join("ProblemsNew"));
    let reference_before_templates = source_census(&reference.join("books/staged"));
    let perl_output = work.path().join("perl-output");
    let rust_output = work.path().join("rust-output");
    let pdflatex = std::env::var("PROBLEMARIUM_TEST_PDFLATEX").unwrap_or_else(|_| {
        String::from_utf8(tool("sh", &["-c", "command -v pdflatex"]))
            .unwrap()
            .trim()
            .to_owned()
    });
    let mut perl = Command::new("perl");
    perl.current_dir(&reference)
        .args(["ArchiveNew.pl", "--source-root"])
        .arg(&reference)
        .args(["--output"])
        .arg(&perl_output)
        .arg("--pdflatex")
        .arg(&pdflatex);
    run(perl, "fresh archived fc63 candidate Perl real-TeX build");

    let rust = Command::new(env!("CARGO_BIN_EXE_problemarium"))
        .args([
            "--format=json",
            "build",
            "--collection",
            "staged",
            "--source-root",
        ])
        .arg(&reference)
        .args(["--output"])
        .arg(&rust_output)
        .args(["--pdflatex", &pdflatex])
        .output()
        .unwrap();
    assert!(
        rust.status.success(),
        "{}",
        String::from_utf8_lossy(&rust.stderr)
    );
    let rust_envelope: Value = serde_json::from_slice(&rust.stdout).unwrap();
    assert_eq!(rust_envelope["operation"], "build");
    assert_eq!(rust_envelope["collection"], "staged");
    assert_eq!(rust_envelope["rendered"], true);
    assert_eq!(
        rust_envelope["counts"],
        serde_json::json!({"topics":1,"problems":1,"attachments":0})
    );
    let perl_pdf = perl_output.join("archivenew/ArchiveNew.pdf");
    let rust_pdf = rust_output.join("archivenew/ArchiveNew.pdf");
    assert_eq!(page_count(&perl_pdf), 6, "fresh fc63 candidate page count");
    assert_eq!(page_count(&rust_pdf), page_count(&perl_pdf));
    assert_eq!(extract_text(&rust_pdf), extract_text(&perl_pdf));
    assert_eq!(
        fs::read(perl_output.join("archivenew/ArchiveNew.tex")).unwrap(),
        fs::read(rust_output.join("archivenew/ArchiveNew.tex")).unwrap()
    );
    assert_eq!(
        fs::read(perl_output.join("archivenew/figure-geometry.tsv")).unwrap(),
        fs::read(rust_output.join("archivenew/figure-geometry.tsv")).unwrap()
    );
    let perl_inventory: Value =
        serde_json::from_slice(&fs::read(perl_output.join("inventory.json")).unwrap()).unwrap();
    let rust_inventory: Value =
        serde_json::from_slice(&fs::read(rust_output.join("inventory.json")).unwrap()).unwrap();
    let row_keys = [
        "topic",
        "problem",
        "title",
        "primary_filename",
        "solution_filename",
        "solution_state",
        "source",
        "solution",
        "figures",
        "references",
    ];
    let perl_rows = perl_inventory["inputs"].as_array().unwrap();
    let rust_rows = rust_inventory["inputs"].as_array().unwrap();
    assert_eq!(perl_rows.len(), 1);
    assert_eq!(rust_rows.len(), perl_rows.len());
    for (key, left, right) in row_keys
        .iter()
        .map(|key| (*key, &perl_rows[0][*key], &rust_rows[0][*key]))
    {
        assert_eq!(left, right, "candidate inventory field {key}");
    }
    assert_eq!(
        rust_rows[0]["stem"], "R13",
        "Rust stem follows the pinned _stem rule for New/014-R13"
    );
    assert_eq!(rust_rows[0]["topic_title"], "New");
    assert_eq!(rust_rows[0]["problem_scripts"], serde_json::json!([]));
    assert_eq!(rust_rows[0]["solution_scripts"], serde_json::json!([]));
    assert_eq!(rust_rows[0]["movies"], serde_json::json!([]));
    assert_eq!(perl_inventory["attachments"], rust_inventory["attachments"]);
    assert!(perl_inventory["attachments"].as_array().unwrap().is_empty());
    assert_eq!(
        pdf_hrefs(&rust_pdf),
        pdf_hrefs(&perl_pdf),
        "actual PDF link targets"
    );
    assert_eq!(
        pdf_hrefs(&rust_pdf)
            .iter()
            .filter(|href| href.contains("://"))
            .count(),
        0
    );
    assert_eq!(
        source_census(&checkout.join("ProblemsNew")),
        before_collection,
        "checked-out candidate source unchanged"
    );
    assert_eq!(
        source_census(&checkout.join("books/staged")),
        before_templates,
        "checked-out templates unchanged"
    );
    assert_eq!(
        source_census(&reference.join("ProblemsNew")),
        reference_before_collection,
        "archived candidate source unchanged"
    );
    assert_eq!(
        source_census(&reference.join("books/staged")),
        reference_before_templates,
        "archived templates unchanged"
    );
}
