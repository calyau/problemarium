#![forbid(unsafe_code)]
#![allow(clippy::unwrap_used)]

mod common;

use common::{
    PIN, cli, current_header, earlier_template_layout, fixture, write_config, write_executable,
};
use problemarium::{
    BuildRequest, Cancellation, ConfigOverrides, ConfigRequest, build, discover, load_config,
    validate,
};
use serde_json::Value;
use sha2::{Digest, Sha256};
use std::collections::BTreeMap;
use std::fs;
use std::io::Write;
use std::path::Path;
use std::process::{Command, Stdio};

fn pinned_bytes(path: &str) -> Vec<u8> {
    let root = Path::new(env!("CARGO_MANIFEST_DIR"));
    let output = Command::new("git")
        .current_dir(root)
        .args(["show", &format!("{PIN}:{path}")])
        .output()
        .unwrap();
    assert!(output.status.success(), "pinned witness {path}");
    output.stdout
}

fn command_output(command: &mut Command, label: &str) -> Vec<u8> {
    let output = command
        .output()
        .unwrap_or_else(|error| panic!("{label}: {error}"));
    assert!(
        output.status.success(),
        "{label}: {}",
        String::from_utf8_lossy(&output.stderr)
    );
    output.stdout
}

fn source_census(root: &Path) -> BTreeMap<String, String> {
    fn visit(root: &Path, directory: &Path, entries: &mut BTreeMap<String, String>) {
        let mut children: Vec<_> = fs::read_dir(directory)
            .unwrap()
            .map(|entry| entry.unwrap().path())
            .collect();
        children.sort();
        for path in children {
            let metadata = fs::symlink_metadata(&path).unwrap();
            let relative = path
                .strip_prefix(root)
                .unwrap()
                .to_string_lossy()
                .into_owned();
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
            if metadata.is_dir() {
                entries.insert(relative, format!("dir:{mode}:{modified}"));
                visit(root, &path, entries);
            } else if metadata.is_file() {
                let bytes = fs::read(&path).unwrap();
                let hash = format!("{:x}", Sha256::digest(&bytes));
                entries.insert(
                    relative,
                    format!("file:{mode}:{}:{modified}:{hash}", bytes.len()),
                );
            } else if metadata.file_type().is_symlink() {
                entries.insert(
                    relative,
                    format!("symlink:{mode}:{}", fs::read_link(path).unwrap().display()),
                );
            }
        }
    }

    let mut entries = BTreeMap::new();
    visit(root, root, &mut entries);
    entries
}

fn convert_line_endings(bytes: &[u8], line_ending: &[u8]) -> Vec<u8> {
    let mut lines = Vec::new();
    let mut current = Vec::new();
    let mut index = 0;
    while index < bytes.len() {
        match bytes[index] {
            b'\r' => {
                lines.push(std::mem::take(&mut current));
                if bytes.get(index + 1) == Some(&b'\n') {
                    index += 1;
                }
            }
            b'\n' => lines.push(std::mem::take(&mut current)),
            byte => current.push(byte),
        }
        index += 1;
    }
    let had_trailing_newline = bytes
        .last()
        .is_some_and(|byte| matches!(byte, b'\r' | b'\n'));
    if !current.is_empty() || !had_trailing_newline {
        lines.push(current);
    }
    let mut converted = Vec::new();
    for (index, line) in lines.iter().enumerate() {
        if index > 0 {
            converted.extend_from_slice(line_ending);
        }
        converted.extend_from_slice(line);
    }
    if had_trailing_newline {
        converted.extend_from_slice(line_ending);
    }
    converted
}

fn page_count(path: &Path) -> String {
    let output = Command::new("pdfinfo")
        .arg(path)
        .output()
        .expect("Poppler pdfinfo is installed for real PDF comparisons");
    assert!(
        output.status.success(),
        "{}",
        String::from_utf8_lossy(&output.stderr)
    );
    String::from_utf8(output.stdout)
        .unwrap()
        .lines()
        .find(|line| line.starts_with("Pages:"))
        .unwrap()
        .split_whitespace()
        .last()
        .unwrap()
        .to_owned()
}

fn archive_commit_reference(root: &Path, destination: &Path, commit: &str) {
    let archive = Command::new("git")
        .current_dir(root)
        .args(["archive", "--format=tar", commit])
        .output()
        .expect("git archive is available for the committed source reference");
    assert!(
        archive.status.success(),
        "git archive: {}",
        String::from_utf8_lossy(&archive.stderr)
    );
    let mut tar = Command::new("tar")
        .args(["-x", "-C"])
        .arg(destination)
        .stdin(Stdio::piped())
        .spawn()
        .expect("tar is available to extract the current-main reference");
    tar.stdin
        .take()
        .expect("tar stdin")
        .write_all(&archive.stdout)
        .expect("write committed source archive");
    assert!(tar.wait().expect("wait for archive extraction").success());
}

fn archive_main_reference(root: &Path, destination: &Path) {
    archive_commit_reference(
        root,
        destination,
        "fc63ef9fc03a65a6cf740666341f5c5db5be926f",
    );
}

#[test]
fn real_perl_and_rust_builds_match_the_408_two_specimen_pdf() {
    let source_checkout = Path::new(env!("CARGO_MANIFEST_DIR"));
    let (_fixture_guard, fixture_root) = fixture();
    let work = tempfile::tempdir().unwrap();
    let perl_source = work.path().join("perl-408");
    fs::create_dir(&perl_source).unwrap();
    archive_commit_reference(source_checkout, &perl_source, PIN);
    for file in ["Archive.pl", "lib/Problemarium/Builder.pm"] {
        assert_eq!(
            fs::read(perl_source.join(file)).unwrap(),
            pinned_bytes(file),
            "Perl oracle must remain the 408492d witness"
        );
    }
    let perl_output = work.path().join("perl");
    let rust_output = work.path().join("rust");
    let pdflatex = std::env::var("PROBLEMARIUM_TEST_PDFLATEX").unwrap_or_else(|_| {
        let output = Command::new("sh")
            .args(["-c", "command -v pdflatex"])
            .output()
            .unwrap();
        assert!(
            output.status.success(),
            "pdflatex must be installed for the required real-TeX test"
        );
        String::from_utf8(output.stdout).unwrap().trim().to_owned()
    });
    let mut perl = Command::new("perl");
    perl.current_dir(&perl_source)
        .args(["Archive.pl", "--source-root"])
        .arg(&fixture_root)
        .arg("--output")
        .arg(&perl_output)
        .arg("--pdflatex")
        .arg(&pdflatex);
    command_output(&mut perl, "pinned Perl real-TeX build");
    let mut rust = cli();
    rust.args(["--format=json", "build", "--source-root"])
        .arg(&fixture_root)
        .arg("--output")
        .arg(&rust_output)
        .arg("--pdflatex")
        .arg(&pdflatex);
    let result = rust.output().unwrap();
    assert!(
        result.status.success(),
        "Rust real-TeX build: {}",
        String::from_utf8_lossy(&result.stderr)
    );
    let envelope: Value = serde_json::from_slice(&result.stdout).unwrap();
    assert_eq!(envelope["operation"], "build");
    assert_eq!(envelope["outcome"], "success");
    assert_eq!(envelope["rendered"], true);
    assert_eq!(
        envelope["counts"],
        serde_json::json!({"topics": 2, "problems": 2, "attachments": 1})
    );
    let perl_pdf = perl_output.join("archive/Archive.pdf");
    let rust_pdf = rust_output.join("archive/Archive.pdf");
    let pages = page_count(&perl_pdf);
    assert!(
        pages.parse::<usize>().is_ok_and(|count| count > 0),
        "derive the page count from this fresh Perl run"
    );
    assert_eq!(page_count(&rust_pdf), pages);
    assert_eq!(
        Command::new("pdftotext")
            .args(["-layout"])
            .arg(&perl_pdf)
            .arg("-")
            .output()
            .unwrap()
            .stdout,
        Command::new("pdftotext")
            .args(["-layout"])
            .arg(&rust_pdf)
            .arg("-")
            .output()
            .unwrap()
            .stdout,
        "rendered text should match"
    );
    assert_eq!(
        fs::read(perl_output.join("archive/figure-geometry.tsv")).unwrap(),
        fs::read(rust_output.join("archive/figure-geometry.tsv")).unwrap()
    );
    let geometry = fs::read_to_string(perl_output.join("archive/figure-geometry.tsv")).unwrap();
    assert_eq!(geometry.lines().skip(1).count(), 4);
    assert_eq!(
        fs::read(
            perl_output
                .join("archive/Auxfiles/10-Differential-Equations/001-diff-eq-1/diffplot1sol.m")
        )
        .unwrap(),
        fs::read(
            rust_output
                .join("archive/Auxfiles/10-Differential-Equations/001-diff-eq-1/diffplot1sol.m")
        )
        .unwrap()
    );
    let perl_inventory: Value =
        serde_json::from_slice(&fs::read(perl_output.join("inventory.json")).unwrap()).unwrap();
    let rust_inventory: Value =
        serde_json::from_slice(&fs::read(rust_output.join("inventory.json")).unwrap()).unwrap();
    assert_eq!(perl_inventory["topics"], rust_inventory["topics"]);
    assert_eq!(perl_inventory["problems"], rust_inventory["problems"]);
    assert_eq!(perl_inventory["inputs"].as_array().unwrap().len(), 2);
    assert_eq!(rust_inventory["inputs"].as_array().unwrap().len(), 2);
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
    for (perl_row, rust_row) in perl_inventory["inputs"]
        .as_array()
        .unwrap()
        .iter()
        .zip(rust_inventory["inputs"].as_array().unwrap())
    {
        for key in row_keys {
            assert_eq!(perl_row[key], rust_row[key], "inventory input field {key}");
        }
    }
    assert_eq!(perl_inventory["attachments"], rust_inventory["attachments"]);
    let attachments = perl_inventory["attachments"].as_array().unwrap();
    assert_eq!(attachments.len(), 1);
    assert_eq!(attachments[0]["role"], "solution");
    assert_eq!(
        attachments[0]["sha256"],
        "ae7487c83371ec26adf6616cb334c0cd1721d4fcb56885664ec43974ae010ada"
    );
}

#[test]
fn fresh_current_main_and_rust_builds_match_full_semantics_and_real_pdf() {
    const CURRENT_MAIN: &str = "fc63ef9fc03a65a6cf740666341f5c5db5be926f";
    let source_checkout = Path::new(env!("CARGO_MANIFEST_DIR"));
    let work = tempfile::tempdir().unwrap();
    let reference = work.path().join("fc63-main");
    fs::create_dir(&reference).unwrap();
    let witness = Command::new("git")
        .current_dir(source_checkout)
        .args(["rev-parse", CURRENT_MAIN])
        .output()
        .expect("git is available for the current-main witness");
    assert!(witness.status.success());
    assert_eq!(
        String::from_utf8(witness.stdout).unwrap().trim(),
        CURRENT_MAIN
    );
    archive_main_reference(source_checkout, &reference);

    let before = source_census(&reference);
    assert_eq!(
        before
            .values()
            .filter(|value| value.starts_with("file:"))
            .count(),
        1927,
        "current-main source archive file census"
    );
    let perl_output = work.path().join("perl-output");
    let rust_output = work.path().join("rust-output");
    let pdflatex = std::env::var("PROBLEMARIUM_TEST_PDFLATEX").unwrap_or_else(|_| {
        let output = Command::new("sh")
            .args(["-c", "command -v pdflatex"])
            .output()
            .unwrap();
        assert!(
            output.status.success(),
            "pdflatex is installed for full-main real-TeX comparison"
        );
        String::from_utf8(output.stdout).unwrap().trim().to_owned()
    });

    let mut perl = Command::new("perl");
    perl.current_dir(&reference)
        .args(["Archive.pl", "--source-root"])
        .arg(&reference)
        .arg("--output")
        .arg(&perl_output)
        .arg("--pdflatex")
        .arg(&pdflatex);
    command_output(&mut perl, "fresh fc63 Perl full-main build");

    let mut rust = cli();
    rust.args(["--format=json", "build", "--source-root"])
        .arg(&reference)
        .arg("--output")
        .arg(&rust_output)
        .arg("--pdflatex")
        .arg(&pdflatex);
    let rust_result = rust.output().unwrap();
    assert!(
        rust_result.status.success(),
        "Rust current-main build: {}",
        String::from_utf8_lossy(&rust_result.stderr)
    );
    let rust_envelope: Value = serde_json::from_slice(&rust_result.stdout).unwrap();
    assert_eq!(rust_envelope["operation"], "build");
    assert_eq!(rust_envelope["outcome"], "success");
    assert_eq!(rust_envelope["rendered"], true);
    assert_eq!(
        rust_envelope["counts"],
        serde_json::json!({"topics":20,"problems":213,"attachments":40})
    );

    let perl_pdf = perl_output.join("archive/Archive.pdf");
    let rust_pdf = rust_output.join("archive/Archive.pdf");
    let pages = page_count(&perl_pdf);
    assert!(pages.parse::<usize>().is_ok_and(|count| count > 0));
    assert_eq!(page_count(&rust_pdf), pages);
    let mut perl_text = Command::new("pdftotext");
    perl_text.args(["-layout"]).arg(&perl_pdf).arg("-");
    let perl_text = command_output(&mut perl_text, "extract full-main Perl PDF text");
    let mut rust_text = Command::new("pdftotext");
    rust_text.args(["-layout"]).arg(&rust_pdf).arg("-");
    assert_eq!(
        perl_text,
        command_output(&mut rust_text, "extract full-main Rust PDF text"),
        "complete ordered PDF text"
    );
    assert_eq!(
        fs::read(perl_output.join("archive/figure-geometry.tsv")).unwrap(),
        fs::read(rust_output.join("archive/figure-geometry.tsv")).unwrap(),
        "all figure geometry records"
    );
    assert_eq!(
        fs::read(perl_output.join("archive/Archive.tex")).unwrap(),
        fs::read(rust_output.join("archive/Archive.tex")).unwrap(),
        "generated driver bytes and attachment links"
    );

    let perl_inventory: Value =
        serde_json::from_slice(&fs::read(perl_output.join("inventory.json")).unwrap()).unwrap();
    let rust_inventory: Value =
        serde_json::from_slice(&fs::read(rust_output.join("inventory.json")).unwrap()).unwrap();
    assert_eq!(perl_inventory["topics"], rust_inventory["topics"]);
    assert_eq!(perl_inventory["problems"], rust_inventory["problems"]);
    let perl_inputs = perl_inventory["inputs"].as_array().unwrap();
    let rust_inputs = rust_inventory["inputs"].as_array().unwrap();
    assert_eq!(perl_inputs.len(), 213);
    assert_eq!(rust_inputs.len(), 213);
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
    let mut figure_entries = 0;
    for (index, (perl_row, rust_row)) in perl_inputs.iter().zip(rust_inputs).enumerate() {
        for key in row_keys {
            assert_eq!(perl_row[key], rust_row[key], "input[{index}].{key}");
        }
        figure_entries += perl_row["figures"].as_object().unwrap().len();
    }
    assert_eq!(figure_entries, 438);

    let perl_attachments = perl_inventory["attachments"].as_array().unwrap();
    let rust_attachments = rust_inventory["attachments"].as_array().unwrap();
    assert_eq!(perl_attachments.len(), 40);
    assert_eq!(rust_attachments.len(), 40);
    for (index, (perl_row, rust_row)) in perl_attachments.iter().zip(rust_attachments).enumerate() {
        for key in ["source", "destination", "filename", "role", "sha256"] {
            assert_eq!(perl_row[key], rust_row[key], "attachment[{index}].{key}");
        }
        let destination = Path::new(perl_row["destination"].as_str().unwrap());
        let perl_bytes = fs::read(perl_output.join(destination)).unwrap();
        let rust_bytes = fs::read(rust_output.join(destination)).unwrap();
        assert_eq!(perl_bytes, rust_bytes, "copied export {destination:?}");
        let source = Path::new(perl_row["source"].as_str().unwrap());
        assert_eq!(perl_bytes, fs::read(reference.join(source)).unwrap());
    }
    assert_eq!(
        before,
        source_census(&reference),
        "reference source preservation"
    );
}

#[test]
fn attachment_inventory_keeps_legacy_role_order_when_names_sort_differently() {
    let (_fixture_guard, root) = fixture();
    let problem = root.join("Problems/01-1st-Order-Systems/001-First-Order");
    fs::write(problem.join("eqpos.m"), b"% problem script\n").unwrap();
    fs::write(
        problem.join("Eqblockedspringssol.m"),
        b"% solution script\n",
    )
    .unwrap();
    let work = tempfile::tempdir().unwrap();
    let output = work.path().join("generated");
    let result = cli()
        .args(["--format=json", "build", "--source-root"])
        .arg(&root)
        .arg("--output")
        .arg(&output)
        .arg("--generate-only")
        .output()
        .unwrap();
    assert!(
        result.status.success(),
        "{}",
        String::from_utf8_lossy(&result.stdout)
    );
    let inventory: Value =
        serde_json::from_slice(&fs::read(output.join("inventory.json")).unwrap()).unwrap();
    let attachments = inventory["attachments"].as_array().unwrap();
    assert_eq!(attachments[0]["filename"], "eqpos.m");
    assert_eq!(attachments[0]["role"], "problem");
    assert_eq!(attachments[1]["filename"], "Eqblockedspringssol.m");
    assert_eq!(attachments[1]["role"], "solution");
}

#[test]
fn escaped_download_template_is_expanded_once_for_original_and_snapshot_inventories() {
    const EXPECTED_SOURCE: &str = "Problems/10-Differential-Equations/001-diff-eq-1/diffplot1sol.m";
    const SCRIPT_SHA256: &str = "ae7487c83371ec26adf6616cb334c0cd1721d4fcb56885664ec43974ae010ada";
    let (_fixture_guard, root) = fixture();
    let before = source_census(&root);
    let work = tempfile::tempdir().unwrap();
    let config = work.path().join("escaped-downloads.toml");
    write_config(
        &config,
        "[output]\ndownloads = \"archive/Auxfiles/{{topic}}/{topic}/{problem}/prefix-{{filename}}-{filename}\"\n",
    );
    let output = work.path().join("generated");
    let result = cli()
        .args(["--format=json", "build", "--source-root"])
        .arg(&root)
        .arg("--output")
        .arg(&output)
        .arg("--config")
        .arg(&config)
        .arg("--generate-only")
        .output()
        .unwrap();
    assert!(
        result.status.success(),
        "{}",
        String::from_utf8_lossy(&result.stdout)
    );
    let envelope: Value = serde_json::from_slice(&result.stdout).unwrap();
    assert_eq!(envelope["operation"], "build");
    assert_eq!(envelope["outcome"], "success");
    assert_eq!(envelope["rendered"], false);
    assert_eq!(
        envelope["counts"],
        serde_json::json!({"topics": 2, "problems": 2, "attachments": 1})
    );
    assert!(
        envelope["artifacts"]
            .as_array()
            .unwrap()
            .iter()
            .all(|artifact| { artifact["role"] != "pdf" })
    );
    assert!(!output.join("archive/Archive.pdf").exists());

    let inventory: Value =
        serde_json::from_slice(&fs::read(output.join("inventory.json")).unwrap()).unwrap();
    let attachments = inventory["attachments"].as_array().unwrap();
    assert_eq!(attachments.len(), 1);
    let attachment = &attachments[0];
    let expected_destination = "archive/Auxfiles/{topic}/10-Differential-Equations/001-diff-eq-1/prefix-{filename}-diffplot1sol.m";
    assert_eq!(attachment["destination"], expected_destination);
    assert_eq!(attachment["source"], EXPECTED_SOURCE);
    assert_eq!(attachment["filename"], "diffplot1sol.m");
    assert_eq!(attachment["role"], "solution");
    assert_eq!(attachment["sha256"], SCRIPT_SHA256);
    assert_eq!(
        fs::read(output.join(expected_destination)).unwrap(),
        pinned_bytes(EXPECTED_SOURCE)
    );
    assert_eq!(source_census(&root), before);
}

#[test]
fn download_template_rejections_do_not_publish_or_write_outside_stage() {
    let (_fixture_guard, root) = fixture();
    let before = source_census(&root);
    let work = tempfile::tempdir().unwrap();
    let absolute_target = work
        .path()
        .join("absolute-10-Differential-Equations-diffplot1sol.m");
    let traversal_target = work.path().join("outside-diffplot1sol.m");
    let cases: [(&str, String, &str); 5] = [
        (
            "unknown",
            "archive/{not_a_capture}/{filename}".to_owned(),
            "E_CONFIG",
        ),
        (
            "unmatched",
            "archive/{topic/{filename".to_owned(),
            "E_CONFIG",
        ),
        ("collision", "inventory.json".to_owned(), "E_CONFIG"),
        (
            "absolute",
            format!("{}/absolute-{{topic}}-{{filename}}", work.path().display()),
            "E_CONFIG",
        ),
        (
            "traversal",
            "archive/Auxfiles/{topic}/{problem}/{filename}/../../../../../../outside-{filename}"
                .to_owned(),
            "E_IO",
        ),
    ];

    for (name, downloads, expected_code) in cases {
        let config = work.path().join(format!("{name}.toml"));
        write_config(&config, &format!("[output]\ndownloads = {downloads:?}\n"));
        let output = work.path().join(format!("output-{name}"));
        let result = cli()
            .args(["--format=json", "build", "--source-root"])
            .arg(&root)
            .arg("--output")
            .arg(&output)
            .arg("--config")
            .arg(&config)
            .arg("--generate-only")
            .output()
            .unwrap();
        assert_eq!(result.status.code(), Some(1), "case {name}");
        let envelope: Value = serde_json::from_slice(&result.stdout).unwrap();
        assert_eq!(envelope["outcome"], "error", "case {name}");
        assert_eq!(envelope["diagnostic"]["code"], expected_code, "case {name}");
        assert_eq!(envelope["output"], Value::Null, "case {name}");
        assert_eq!(envelope["artifacts"], serde_json::json!([]), "case {name}");
        assert!(!output.exists(), "case {name} published output");
        assert!(
            !output.join("archive/Archive.pdf").exists(),
            "case {name} PDF"
        );
    }

    assert!(!absolute_target.exists());
    assert!(!traversal_target.exists());
    assert_eq!(source_census(&root), before);
}

#[cfg(unix)]
#[test]
fn real_pdflatex_symlink_name_is_preserved_for_format_selection() {
    use std::os::unix::fs::symlink;
    let (_fixture_guard, root) = fixture();
    let temp = tempfile::tempdir().unwrap();
    let engine = std::env::var("PROBLEMARIUM_TEST_PDFLATEX").unwrap_or_else(|_| {
        let output = Command::new("sh")
            .args(["-c", "command -v pdflatex"])
            .output()
            .unwrap();
        assert!(output.status.success());
        String::from_utf8(output.stdout).unwrap().trim().to_owned()
    });
    let alias_dir = temp.path().join("texbin");
    fs::create_dir(&alias_dir).unwrap();
    let alias = alias_dir.join("pdflatex");
    symlink(&engine, &alias).unwrap();
    let output_path = temp.path().join("alias-build");
    let result = cli()
        .args(["--format=json", "build", "--source-root"])
        .arg(&root)
        .arg("--output")
        .arg(&output_path)
        .arg("--pdflatex")
        .arg(&alias)
        .output()
        .unwrap();
    assert!(
        result.status.success(),
        "{}",
        String::from_utf8_lossy(&result.stdout)
    );
    assert!(output_path.join("archive/Archive.pdf").is_file());
}

#[test]
fn library_inventory_growth_keeps_logical_ids_separate_from_paths_and_never_needs_tex() {
    let (_fixture_guard, root) = fixture();
    fs::create_dir_all(root.join("Problems/01-1st-Order-Systems/002-Added")).unwrap();
    fs::write(
        root.join("Problems/01-1st-Order-Systems/002-Added/Added.tex"),
        b"%Added problem\n",
    )
    .unwrap();
    fs::create_dir_all(root.join("Problems/20-Growth/001-Another")).unwrap();
    fs::write(
        root.join("Problems/20-Growth/001-Another/Another.tex"),
        b"%Another topic problem\n",
    )
    .unwrap();
    let before = source_census(&root);
    let cwd = std::env::current_dir().unwrap();
    let mut request = ConfigRequest::new(root.clone(), cwd);
    request.overrides = ConfigOverrides {
        pdflatex: Some("nonexistent-tex-engine".to_owned()),
    };
    let config = load_config(&request).unwrap();
    let inventory = validate(discover(&config).unwrap()).unwrap();
    let inventory = inventory.inventory();
    assert_eq!(inventory.topic_count(), 3);
    assert_eq!(inventory.problem_count(), 4);
    let projected = serde_json::to_value(inventory).unwrap();
    assert_eq!(
        projected["topics"]
            .as_array()
            .unwrap()
            .iter()
            .map(|topic| topic["name"].as_str().unwrap())
            .collect::<Vec<_>>(),
        [
            "01-1st-Order-Systems",
            "10-Differential-Equations",
            "20-Growth"
        ]
    );
    let problem_rows: Vec<_> = projected["topics"]
        .as_array()
        .unwrap()
        .iter()
        .flat_map(|topic| topic["problems"].as_array().unwrap())
        .collect();
    assert_eq!(
        problem_rows
            .iter()
            .map(|problem| problem["id"].as_str().unwrap())
            .collect::<Vec<_>>(),
        [
            "01-1st-Order-Systems/001-First-Order",
            "01-1st-Order-Systems/002-Added",
            "10-Differential-Equations/001-diff-eq-1",
            "20-Growth/001-Another"
        ]
    );
    assert_eq!(problem_rows[0]["solution_state"], "absent");
    assert_eq!(problem_rows[1]["solution_state"], "absent");
    assert_eq!(problem_rows[2]["solution_state"], "nonempty");
    assert_eq!(problem_rows[3]["solution_state"], "absent");
    assert!(problem_rows.iter().all(|problem| {
        problem["problem_scripts"].is_array()
            && problem["solution_scripts"].is_array()
            && problem["figures"].is_object()
    }));
    let added = &problem_rows[3];
    assert_ne!(added["id"], added["source_path"]);
    assert!(root.join(added["source_path"].as_str().unwrap()).is_file());
    let output = tempfile::tempdir().unwrap();
    problemarium::build(
        &problemarium::BuildRequest {
            config: config.clone(),
            output: output.path().join("growth-build"),
            generate_only: true,
        },
        &problemarium::Cancellation::new(),
    )
    .unwrap();
    assert_eq!(
        before,
        source_census(&root),
        "source inputs remain read-only"
    );
}

#[test]
fn concurrent_library_builds_keep_caller_cwd_and_source_unchanged() {
    let (_fixture_guard, root) = fixture();
    let cwd = std::env::current_dir().unwrap();
    let before = source_census(&root);
    let config = load_config(&ConfigRequest::new(root.clone(), cwd.clone())).unwrap();
    let temp = tempfile::tempdir().unwrap();
    let output_a = temp.path().join("library-a");
    let output_b = temp.path().join("library-b");
    let config_a = config.clone();
    let config_b = config.clone();
    let a = std::thread::spawn(move || {
        build(
            &BuildRequest {
                config: config_a,
                output: output_a,
                generate_only: true,
            },
            &Cancellation::new(),
        )
    });
    let b = std::thread::spawn(move || {
        build(
            &BuildRequest {
                config: config_b,
                output: output_b,
                generate_only: true,
            },
            &Cancellation::new(),
        )
    });
    let result_a = a.join().unwrap().unwrap();
    let result_b = b.join().unwrap().unwrap();
    assert!(!result_a.rendered && !result_b.rendered);
    assert!(result_a.output.is_dir() && result_b.output.is_dir());
    assert_eq!(cwd, std::env::current_dir().unwrap());
    assert_eq!(before, source_census(&root));
}

#[test]
fn configured_template_selection_prefers_current_and_allows_only_absence_fallback() {
    let (_fixture_guard, root) = fixture();
    let cwd = std::env::current_dir().unwrap();
    let config = load_config(&ConfigRequest::new(root.clone(), cwd.clone())).unwrap();
    assert!(config.template_root().ends_with("books/main"));

    earlier_template_layout(&root);
    let config = load_config(&ConfigRequest::new(root.clone(), cwd.clone())).unwrap();
    assert!(config.template_root().ends_with("archive"));

    let (_fixture_guard, root) = fixture();
    fs::create_dir_all(root.join("archive")).unwrap();
    fs::copy(
        current_header(&root),
        root.join("archive/ArchiveHeader.tex"),
    )
    .unwrap();
    fs::copy(
        root.join("books/main/nosolution.tex"),
        root.join("archive/nosolution.tex"),
    )
    .unwrap();
    fs::remove_file(root.join("books/main/nosolution.tex")).unwrap();
    let error = load_config(&ConfigRequest::new(root, cwd)).unwrap_err();
    assert_eq!(error.code, problemarium::ErrorCode::Input);
}

#[test]
fn current_and_legacy_template_markers_reach_the_generated_driver_and_match_perl() {
    let source_checkout = Path::new(env!("CARGO_MANIFEST_DIR"));
    let perl_archive = tempfile::tempdir().unwrap();
    let perl_source = perl_archive.path().join("source-408");
    fs::create_dir(&perl_source).unwrap();
    archive_commit_reference(source_checkout, &perl_source, PIN);
    for legacy in [false, true] {
        let (_fixture_guard, root) = fixture();
        if legacy {
            earlier_template_layout(&root);
        } else {
            let fallback = root.join("archive");
            fs::create_dir_all(&fallback).unwrap();
            fs::copy(current_header(&root), fallback.join("ArchiveHeader.tex")).unwrap();
            fs::copy(
                root.join("books/main/nosolution.tex"),
                fallback.join("nosolution.tex"),
            )
            .unwrap();
            use std::io::Write;
            fs::OpenOptions::new()
                .append(true)
                .open(fallback.join("ArchiveHeader.tex"))
                .unwrap()
                .write_all(b"% nonpreferred fallback marker\n")
                .unwrap();
        }
        let template = if legacy {
            root.join("archive/ArchiveHeader.tex")
        } else {
            current_header(&root)
        };
        let marker = if legacy {
            "% selected legacy template marker\n"
        } else {
            "% selected current template marker\n"
        };
        use std::io::Write;
        fs::OpenOptions::new()
            .append(true)
            .open(&template)
            .unwrap()
            .write_all(marker.as_bytes())
            .unwrap();

        let work = tempfile::tempdir().unwrap();
        let perl_output = work.path().join("perl");
        let rust_output = work.path().join("rust");
        let mut perl = Command::new("perl");
        perl.current_dir(&perl_source)
            .args(["Archive.pl", "--generate-only", "--source-root"])
            .arg(&root)
            .arg("--output")
            .arg(&perl_output);
        command_output(&mut perl, "pinned Perl template generation");

        let mut rust = cli();
        rust.args(["--format=json", "build", "--generate-only", "--source-root"])
            .arg(&root)
            .arg("--output")
            .arg(&rust_output);
        let rust_result = rust.output().unwrap();
        assert!(
            rust_result.status.success(),
            "Rust template generation: {}",
            String::from_utf8_lossy(&rust_result.stderr)
        );

        let perl_driver = fs::read(perl_output.join("archive/Archive.tex")).unwrap();
        let rust_driver = fs::read(rust_output.join("archive/Archive.tex")).unwrap();
        assert_eq!(rust_driver, perl_driver, "legacy layout: {legacy}");
        assert!(
            rust_driver
                .windows(marker.trim_end().len())
                .any(|window| window == marker.trim_end().as_bytes())
        );
        if !legacy {
            assert!(
                !rust_driver
                    .windows(b"nonpreferred fallback marker".len())
                    .any(|window| window == b"nonpreferred fallback marker")
            );
        }
    }
}

#[test]
fn cross_role_title_aliases_are_ambiguous_in_inventory_driver_and_preflight() {
    let source_checkout = Path::new(env!("CARGO_MANIFEST_DIR"));
    let perl_archive = tempfile::tempdir().unwrap();
    let perl_source = perl_archive.path().join("source-408");
    fs::create_dir(&perl_source).unwrap();
    archive_commit_reference(source_checkout, &perl_source, PIN);
    let (_fixture_guard, root) = fixture();
    let first_problem = root.join("Problems/01-1st-Order-Systems/001-First-Order/First-Order.tex");
    let original = fs::read_to_string(&first_problem).unwrap();
    let changed = original.replacen(
        "%First Order Time Constant",
        "%Differential Equations 1 Solution",
        1,
    );
    assert_ne!(changed, original, "fixture title marker was replaced");
    fs::write(&first_problem, &changed).unwrap();

    let work = tempfile::tempdir().unwrap();
    let perl_output = work.path().join("perl");
    let rust_output = work.path().join("rust");
    let mut perl = Command::new("perl");
    perl.current_dir(&perl_source)
        .args(["Archive.pl", "--generate-only", "--source-root"])
        .arg(&root)
        .arg("--output")
        .arg(&perl_output);
    command_output(&mut perl, "pinned Perl cross-role alias generation");
    let rust = cli()
        .args(["--format=json", "build", "--generate-only", "--source-root"])
        .arg(&root)
        .arg("--output")
        .arg(&rust_output)
        .output()
        .unwrap();
    assert!(
        rust.status.success(),
        "{}",
        String::from_utf8_lossy(&rust.stderr)
    );

    let perl_inventory: Value =
        serde_json::from_slice(&fs::read(perl_output.join("inventory.json")).unwrap()).unwrap();
    let rust_inventory: Value =
        serde_json::from_slice(&fs::read(rust_output.join("inventory.json")).unwrap()).unwrap();
    for inventory in [&perl_inventory, &rust_inventory] {
        assert_eq!(
            inventory["inputs"][0]["references"]["problem_aliases"],
            serde_json::json!([])
        );
        assert_eq!(
            inventory["inputs"][1]["references"]["solution_aliases"],
            serde_json::json!([])
        );
    }
    let perl_driver = fs::read(perl_output.join("archive/Archive.tex")).unwrap();
    let rust_driver = fs::read(rust_output.join("archive/Archive.tex")).unwrap();
    assert_eq!(rust_driver, perl_driver);
    let driver = String::from_utf8(rust_driver).unwrap();
    assert!(driver.contains("\\pmDeclareAmbiguous{Differential Equations 1 Solution}"));
    assert!(!driver.contains("\\pmDeclareAlias{Differential Equations 1 Solution}"));

    let reference = format!("{changed}\n\\probref{{Differential Equations 1 Solution}}\n");
    fs::write(&first_problem, reference).unwrap();
    let cwd = std::env::current_dir().unwrap();
    let config = load_config(&ConfigRequest::new(root.clone(), cwd)).unwrap();
    let error = validate(discover(&config).unwrap()).unwrap_err();
    assert!(error.message.contains("ambiguous legacy \\probref"));
    let mut perl_reference = Command::new("perl");
    perl_reference
        .current_dir(&perl_source)
        .args(["Archive.pl", "--generate-only", "--source-root"])
        .arg(&root)
        .arg("--output")
        .arg(work.path().join("ambiguous-perl"));
    let perl_error = perl_reference.output().unwrap();
    assert!(!perl_error.status.success());
    assert!(String::from_utf8_lossy(&perl_error.stderr).contains("ambiguous legacy \\probref"));
}

#[cfg(unix)]
#[test]
fn selected_template_ancestor_symlink_is_rejected() {
    use std::os::unix::fs::symlink;
    let (_fixture_guard, root) = fixture();
    let templates = tempfile::tempdir().unwrap();
    fs::create_dir_all(templates.path().join("main")).unwrap();
    fs::copy(
        current_header(&root),
        templates.path().join("main/ArchiveHeader.tex"),
    )
    .unwrap();
    fs::copy(
        root.join("books/main/nosolution.tex"),
        templates.path().join("main/nosolution.tex"),
    )
    .unwrap();
    fs::remove_dir_all(root.join("books")).unwrap();
    symlink(templates.path(), root.join("books")).unwrap();
    let error = load_config(&ConfigRequest::new(root.clone(), root)).unwrap_err();
    assert_eq!(error.code, problemarium::ErrorCode::Input);
}

#[cfg(unix)]
#[test]
fn selected_template_directory_header_and_placeholder_symlinks_are_rejected() {
    use std::os::unix::fs::symlink;

    for case in [
        "books-main",
        "current-header",
        "current-placeholder",
        "legacy-header",
        "legacy-placeholder",
    ] {
        let (_fixture_guard, root) = fixture();
        let outside = tempfile::tempdir().unwrap();
        match case {
            "books-main" => {
                let target = outside.path().join("main");
                fs::create_dir(&target).unwrap();
                fs::copy(current_header(&root), target.join("ArchiveHeader.tex")).unwrap();
                fs::copy(
                    root.join("books/main/nosolution.tex"),
                    target.join("nosolution.tex"),
                )
                .unwrap();
                fs::remove_dir_all(root.join("books/main")).unwrap();
                symlink(target, root.join("books/main")).unwrap();
            }
            "current-header" => {
                let path = current_header(&root);
                fs::remove_file(&path).unwrap();
                let external = outside.path().join("header.tex");
                fs::write(&external, b"% external header\n").unwrap();
                symlink(external, path).unwrap();
            }
            "current-placeholder" => {
                let path = root.join("books/main/nosolution.tex");
                fs::remove_file(&path).unwrap();
                let external = outside.path().join("placeholder.tex");
                fs::write(&external, b"% external placeholder\n").unwrap();
                symlink(external, path).unwrap();
            }
            "legacy-header" | "legacy-placeholder" => {
                earlier_template_layout(&root);
                let path = root.join(if case == "legacy-header" {
                    "archive/ArchiveHeader.tex"
                } else {
                    "archive/nosolution.tex"
                });
                fs::remove_file(&path).unwrap();
                let external = outside.path().join("legacy.tex");
                fs::write(&external, b"% external legacy template\n").unwrap();
                symlink(external, path).unwrap();
            }
            _ => unreachable!(),
        }
        let output = outside.path().join(format!("output-{case}"));
        let result = cli()
            .args(["--format=json", "build", "--source-root"])
            .arg(&root)
            .arg("--output")
            .arg(&output)
            .arg("--generate-only")
            .output()
            .unwrap();
        assert_eq!(result.status.code(), Some(1), "case={case}");
        let error: Value = serde_json::from_slice(&result.stdout).unwrap();
        assert_eq!(error["diagnostic"]["code"], "E_INPUT", "case={case}");
        assert!(!output.exists(), "case={case}");
    }
}

#[cfg(unix)]
#[test]
fn selected_source_guards_reject_symlinks_missing_primary_and_case_aliases() {
    use std::os::unix::fs::symlink;

    let temp = tempfile::tempdir().unwrap();
    let cases = ["topic-symlink", "attachment-symlink", "missing-primary"];
    for case in cases {
        let (_fixture_guard, root) = fixture();
        let problem_dir = root.join("Problems/10-Differential-Equations/001-diff-eq-1");
        let primary = problem_dir.join("diff-eq-1.tex");
        match case {
            "topic-symlink" => {
                let target = root.join("Problems/01-1st-Order-Systems");
                symlink(target, root.join("Problems/99-Symlinked-Topic")).unwrap();
            }
            "attachment-symlink" => {
                let attachment = problem_dir.join("diffplot1sol.m");
                fs::rename(&attachment, problem_dir.join("diffplot1sol.m.saved")).unwrap();
                symlink(temp.path().join("outside.m"), attachment).unwrap();
                fs::write(temp.path().join("outside.m"), b"% outside script").unwrap();
            }
            "missing-primary" => {
                fs::rename(&primary, problem_dir.join("diff-eq-1.tex.hidden")).unwrap();
            }
            _ => unreachable!(),
        }
        let output = temp.path().join(format!("guard-{case}"));
        let result = cli()
            .args(["--format=json", "build", "--source-root"])
            .arg(&root)
            .arg("--output")
            .arg(&output)
            .arg("--generate-only")
            .output()
            .unwrap();
        assert_eq!(result.status.code(), Some(1), "case={case}");
        let error: Value = serde_json::from_slice(&result.stdout).unwrap();
        assert_eq!(error["diagnostic"]["code"], "E_INPUT", "case={case}");
        assert!(!output.exists(), "case={case}");
    }
}

#[cfg(target_os = "linux")]
#[test]
fn case_insensitive_primary_aliases_are_rejected_on_case_sensitive_filesystems() {
    let (_fixture_guard, root) = fixture();
    let problem_dir = root.join("Problems/10-Differential-Equations/001-diff-eq-1");
    fs::copy(
        problem_dir.join("diff-eq-1.tex"),
        problem_dir.join("DIFF-EQ-1.TEX"),
    )
    .unwrap();
    let temp = tempfile::tempdir().unwrap();
    let output = temp.path().join("case-alias");
    let result = cli()
        .args(["--format=json", "build", "--source-root"])
        .arg(&root)
        .arg("--output")
        .arg(&output)
        .arg("--generate-only")
        .output()
        .unwrap();
    assert_eq!(result.status.code(), Some(1));
    let error: Value = serde_json::from_slice(&result.stdout).unwrap();
    assert_eq!(error["diagnostic"]["code"], "E_INPUT");
    assert!(
        error["diagnostic"]["message"]
            .as_str()
            .unwrap()
            .contains("ambiguous case-insensitive match")
    );
    assert!(!output.exists());
}

#[cfg(unix)]
#[test]
fn unreadable_selected_primary_is_an_input_failure() {
    use std::os::unix::fs::PermissionsExt;

    let (_fixture_guard, root) = fixture();
    let primary = root.join(common::PROBLEM_REL);
    fs::set_permissions(&primary, fs::Permissions::from_mode(0o000)).unwrap();
    let temp = tempfile::tempdir().unwrap();
    let output = temp.path().join("unreadable");
    let result = cli()
        .args(["--format=json", "build", "--source-root"])
        .arg(&root)
        .arg("--output")
        .arg(&output)
        .arg("--generate-only")
        .output()
        .unwrap();
    assert_eq!(result.status.code(), Some(1));
    let error: Value = serde_json::from_slice(&result.stdout).unwrap();
    assert_eq!(error["diagnostic"]["code"], "E_IO");
    assert_eq!(error["diagnostic"]["stage"], "discovery");
    assert!(!output.exists());
}

#[test]
fn pdflatex_failure_retains_its_log_and_never_publishes() {
    let (_fixture_guard, root) = fixture();
    let temp = tempfile::tempdir().unwrap();
    let executable = temp.path().join("pdflatex");
    write_executable(
        &executable,
        "#!/bin/sh\nif [ \"$1\" = \"--version\" ]; then echo 'pdflatex failure fixture'; exit 0; fi\nprintf 'intentional TeX failure\\n'\nexit 17\n",
    );
    let output_path = temp.path().join("failed-book");
    let mut command = cli();
    let result = command
        .args(["--format=json", "build", "--source-root"])
        .arg(&root)
        .arg("--output")
        .arg(&output_path)
        .arg("--pdflatex")
        .arg(&executable)
        .output()
        .unwrap();
    assert_eq!(result.status.code(), Some(1));
    let envelope: Value = serde_json::from_slice(&result.stdout).unwrap();
    assert_eq!(envelope["diagnostic"]["code"], "E_RENDER");
    assert_eq!(envelope["diagnostic"]["stage"], "rendering");
    assert_eq!(envelope["counts"]["problems"], 2);
    let retained = envelope["retained_stage"].as_str().unwrap();
    assert!(
        Path::new(retained)
            .join("archive/pdflatex-pass-1.log")
            .is_file()
    );
    assert!(!output_path.exists());
}

#[test]
fn renderer_failure_matrix_retains_context_without_publication() {
    let (_fixture_guard, root) = fixture();
    let temp = tempfile::tempdir().unwrap();
    let missing = temp.path().join("missing-pdflatex");
    let missing_result = cli()
        .args(["--format=json", "build", "--source-root"])
        .arg(&root)
        .arg("--output")
        .arg(temp.path().join("missing-output"))
        .arg("--pdflatex")
        .arg(&missing)
        .output()
        .unwrap();
    assert_eq!(missing_result.status.code(), Some(1));
    let missing_doc: Value = serde_json::from_slice(&missing_result.stdout).unwrap();
    assert_eq!(missing_doc["diagnostic"]["code"], "E_RENDER");
    assert_eq!(missing_doc["diagnostic"]["stage"], "rendering");
    assert!(
        missing_doc["diagnostic"]["message"]
            .as_str()
            .unwrap()
            .contains("executable is missing")
    );
    assert!(Path::new(missing_doc["retained_stage"].as_str().unwrap()).is_dir());
    assert!(!temp.path().join("missing-output").exists());

    #[cfg(unix)]
    {
        use std::os::unix::fs::PermissionsExt;
        let not_executable = temp.path().join("not-executable");
        fs::write(&not_executable, "#!/bin/sh\nexit 0\n").unwrap();
        fs::set_permissions(&not_executable, fs::Permissions::from_mode(0o644)).unwrap();
        let output = temp.path().join("not-executable-output");
        let result = cli()
            .args(["--format=json", "build", "--source-root"])
            .arg(&root)
            .arg("--output")
            .arg(&output)
            .arg("--pdflatex")
            .arg(&not_executable)
            .output()
            .unwrap();
        assert_eq!(result.status.code(), Some(1));
        let error: Value = serde_json::from_slice(&result.stdout).unwrap();
        assert_eq!(error["diagnostic"]["code"], "E_RENDER");
        assert!(!output.exists());
    }

    for (mode, message, expected_log) in [
        ("empty", "PDF is empty", "pdflatex-pass-1.log"),
        ("signal", "signal", "pdflatex-pass-1.log"),
        (
            "geometry",
            "malformed figure geometry record",
            "pdflatex-pass-3.log",
        ),
        ("references", "undefined reference", "pdflatex-pass-3.log"),
    ] {
        let executable = temp.path().join(format!("pdflatex-{mode}"));
        write_executable(
            &executable,
            "#!/bin/sh\nif [ \"$1\" = \"--version\" ]; then echo 'pdflatex matrix fixture'; exit 0; fi\ncase \"$MODE\" in\n  empty) : > Archive.pdf ;;\n  signal) kill -TERM $$ ;;\n  geometry) printf 'fake pdf' > Archive.pdf; printf 'PMFIG|broken\\n' > figure-geometry.raw ;;\n  references) printf 'fake pdf' > Archive.pdf; printf 'LaTeX Warning: Reference missing undefined.\\n' ;;\n  *) exit 19 ;;\nesac\nexit 0\n",
        );
        let output = temp.path().join(format!("failed-{mode}"));
        let result = cli()
            .args(["--format=json", "build", "--source-root"])
            .arg(&root)
            .arg("--output")
            .arg(&output)
            .arg("--pdflatex")
            .arg(&executable)
            .env("MODE", mode)
            .output()
            .unwrap();
        assert_eq!(result.status.code(), Some(1), "mode={mode}");
        let document: Value = serde_json::from_slice(&result.stdout).unwrap();
        assert_eq!(document["diagnostic"]["code"], "E_RENDER", "mode={mode}");
        assert_eq!(document["diagnostic"]["stage"], "rendering", "mode={mode}");
        assert!(
            document["diagnostic"]["message"]
                .as_str()
                .unwrap()
                .contains(message),
            "mode={mode} message={}",
            document["diagnostic"]["message"]
        );
        let retained = Path::new(document["retained_stage"].as_str().unwrap());
        assert!(retained.is_dir(), "mode={mode}");
        assert!(
            retained.join("archive").join(expected_log).is_file(),
            "mode={mode}"
        );
        assert!(!output.exists(), "mode={mode}");
    }
}

#[test]
fn undefined_cp1252_bytes_in_title_body_and_header_fail_losslessly_without_publication() {
    for (location, expected_stage) in [
        ("title", "discovery"),
        ("body", "discovery"),
        ("header", "generation"),
    ] {
        let (_fixture_guard, root) = fixture();
        let target = match location {
            "header" => root.join("books/main/ArchiveHeader.tex"),
            _ => root.join("Problems/01-1st-Order-Systems/001-First-Order/First-Order.tex"),
        };
        let mut bytes = fs::read(&target).unwrap();
        let offset = if location == "title" {
            bytes.insert(1, 0x81);
            1
        } else {
            let offset = bytes.len();
            bytes.push(0x8D);
            offset
        };
        fs::write(&target, bytes).unwrap();
        let before = source_census(&root);
        let output = tempfile::tempdir().unwrap();
        let output_path = output.path().join("bad-encoding");
        let result = cli()
            .args(["--format=json", "build", "--source-root"])
            .arg(&root)
            .arg("--output")
            .arg(&output_path)
            .arg("--generate-only")
            .output()
            .unwrap();
        assert_eq!(result.status.code(), Some(1), "location={location}");
        let document: Value = serde_json::from_slice(&result.stdout).unwrap();
        assert_eq!(document["diagnostic"]["code"], "E_ENCODING");
        assert_eq!(document["diagnostic"]["stage"], expected_stage);
        let message = document["diagnostic"]["message"].as_str().unwrap();
        assert!(message.contains(if location == "title" { "0x81" } else { "0x8D" }));
        assert!(message.contains(&format!("byte offset {offset}")));
        let reported_path = document["diagnostic"]["path"].as_str().unwrap();
        if location == "header" {
            assert!(reported_path.ends_with("ArchiveHeader.tex"));
        } else {
            assert_eq!(
                reported_path,
                fs::canonicalize(&target).unwrap().to_str().unwrap()
            );
        }
        assert!(!output_path.exists());
        assert_eq!(before, source_census(&root), "location={location}");
    }
}

#[test]
fn valid_cp1252_titles_and_headers_preserve_lf_crlf_and_cr_perl_bytes() {
    let source_checkout = Path::new(env!("CARGO_MANIFEST_DIR"));
    let perl_archive = tempfile::tempdir().unwrap();
    let perl_source = perl_archive.path().join("source-408");
    fs::create_dir(&perl_source).unwrap();
    archive_commit_reference(source_checkout, &perl_source, PIN);
    for line_ending in [b"\n".as_slice(), b"\r\n".as_slice(), b"\r".as_slice()] {
        let (_fixture_guard, root) = fixture();
        let primary = root.join("Problems/01-1st-Order-Systems/001-First-Order/First-Order.tex");
        let mut source = fs::read(&primary).unwrap();
        let normalized = convert_line_endings(&source, b"\n");
        let mut lines: Vec<Vec<u8>> = normalized
            .split(|byte| *byte == b'\n')
            .map(<[u8]>::to_vec)
            .collect();
        lines[0] = b"% Caf\xe9 First Order Time Constant".to_vec();
        source.clear();
        for (index, line) in lines.iter().enumerate() {
            if index > 0 {
                source.extend_from_slice(line_ending);
            }
            source.extend_from_slice(line);
        }
        fs::write(&primary, source).unwrap();

        let header = current_header(&root);
        let mut header_bytes = fs::read(&header).unwrap();
        header_bytes = convert_line_endings(&header_bytes, line_ending);
        header_bytes.extend_from_slice(line_ending);
        header_bytes.extend_from_slice(b"% Caf\xe9 header comment");
        fs::write(header, header_bytes).unwrap();

        let work = tempfile::tempdir().unwrap();
        let perl_output = work.path().join("perl");
        let rust_output = work.path().join("rust");
        let mut perl = Command::new("perl");
        perl.current_dir(&perl_source)
            .args(["Archive.pl", "--generate-only", "--source-root"])
            .arg(&root)
            .arg("--output")
            .arg(&perl_output);
        command_output(&mut perl, "pinned Perl valid-CP1252 generation");
        let rust = cli()
            .args(["--format=json", "build", "--generate-only", "--source-root"])
            .arg(&root)
            .arg("--output")
            .arg(&rust_output)
            .output()
            .unwrap();
        assert!(
            rust.status.success(),
            "{}",
            String::from_utf8_lossy(&rust.stderr)
        );
        assert_eq!(
            fs::read(perl_output.join("archive/Archive.tex")).unwrap(),
            fs::read(rust_output.join("archive/Archive.tex")).unwrap(),
            "line-ending bytes: {:?}",
            line_ending
        );
    }
}

#[cfg(unix)]
#[test]
fn relative_executable_is_resolved_from_invocation_directory_and_preserves_name() {
    let (_fixture_guard, root) = fixture();
    let temp = tempfile::tempdir().unwrap();
    fs::create_dir(temp.path().join("bin")).unwrap();
    let executable = temp.path().join("bin/pdflatex");
    write_executable(
        &executable,
        "#!/bin/sh\nif [ \"$1\" = \"--version\" ]; then echo 'pdflatex relative fixture'; exit 0; fi\nprintf 'fake pdf' > Archive.pdf\n",
    );
    let output = temp.path().join("relative-output");
    let result = cli()
        .current_dir(temp.path())
        .args(["--format=json", "build", "--source-root"])
        .arg(&root)
        .arg("--output")
        .arg(&output)
        .args(["--pdflatex", "bin/pdflatex"])
        .output()
        .unwrap();
    assert!(
        result.status.success(),
        "{}",
        String::from_utf8_lossy(&result.stderr)
    );
    let record: Value =
        serde_json::from_slice(&fs::read(output.join("build-record.json")).unwrap()).unwrap();
    assert_eq!(
        record["tools"]["pdflatex"]["version"],
        "pdflatex relative fixture"
    );
}
