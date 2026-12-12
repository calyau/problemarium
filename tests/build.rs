#![allow(clippy::unwrap_used)]

mod common;

use common::{PIN, cli, current_header, earlier_template_layout, fixture, write_executable};
use problemarium::{ConfigOverrides, ConfigRequest, discover, load_config, validate};
use serde_json::Value;
use std::fs;
use std::path::Path;
use std::process::Command;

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

#[test]
fn real_perl_and_rust_builds_match_the_408_two_specimen_pdf() {
    let source_checkout = Path::new(env!("CARGO_MANIFEST_DIR"));
    for file in ["Archive.pl", "lib/Problemarium/Builder.pm"] {
        assert_eq!(
            fs::read(source_checkout.join(file)).unwrap(),
            pinned_bytes(file),
            "Perl oracle must remain the 408492d witness"
        );
    }
    let (_fixture_guard, fixture_root) = fixture();
    let work = tempfile::tempdir().unwrap();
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
    perl.current_dir(source_checkout)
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
    let added: Vec<_> = inventory
        .problems()
        .filter(|problem| problem.topic() == "20-Growth")
        .collect();
    assert_eq!(added.len(), 1);
    assert_eq!(added[0].id().as_str(), "20-Growth/001-Another");
    assert_ne!(
        added[0].id().as_str(),
        added[0].source_path().to_str().unwrap()
    );
    assert!(added[0].source_path().is_file());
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
