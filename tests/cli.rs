#![forbid(unsafe_code)]
#![allow(clippy::unwrap_used)]

mod common;

use common::{cli, fixture, write_config};
use serde_json::Value;
use std::fs;
use std::process::Output;

fn document(output: &Output) -> Value {
    serde_json::from_slice(&output.stdout).unwrap_or_else(|error| {
        panic!(
            "stdout was not one JSON document: {error}; stdout={}",
            String::from_utf8_lossy(&output.stdout)
        )
    })
}

fn isolated() -> assert_cmd::Command {
    let mut command = cli();
    for name in [
        "PROBLEMARIUM_RENDER_PDFLATEX",
        "PROBLEMARIUM_RENDER_PASSES",
        "PROBLEMARIUM_LOGGING_LEVEL",
        "PROBLEMARIUM_LOGGING_COLOURED",
    ] {
        command.env_remove(name);
    }
    command
}

#[test]
fn generate_only_returns_the_original_flat_json_envelope() {
    let (_temp, root) = fixture();
    let output_parent = tempfile::tempdir().unwrap();
    let output_path = output_parent.path().join("book");
    let output = isolated()
        .args(["--format=json", "build", "--source-root"])
        .arg(&root)
        .arg("--output")
        .arg(&output_path)
        .arg("--generate-only")
        .output()
        .expect("run generate-only CLI");
    assert!(
        output.status.success(),
        "{}",
        String::from_utf8_lossy(&output.stderr)
    );
    let value = document(&output);
    assert_eq!(value["schema_version"], 1);
    assert_eq!(value["operation"], "build");
    assert_eq!(value["outcome"], "success");
    assert_eq!(value["collection"], "main");
    assert_eq!(value["rendered"], false);
    assert_eq!(
        value["counts"],
        serde_json::json!({"topics": 2, "problems": 2, "attachments": 1})
    );
    assert!(value["diagnostic"].is_null());
    assert!(value["retained_stage"].is_null());
    assert!(value["output"].as_str().is_some());
    assert!(
        value["artifacts"]
            .as_array()
            .unwrap()
            .iter()
            .any(|artifact| artifact["role"] == "driver")
    );
    let header = fs::read(root.join("books/main/ArchiveHeader.tex")).unwrap();
    let driver = fs::read(output_path.join("archive/Archive.tex")).unwrap();
    assert!(driver.starts_with(&header));
    assert!(output_path.join("build-record.json").is_file());
}

#[test]
fn clap_errors_keep_bootstrap_format_separate_from_argument_validity() {
    let (_temp, root) = fixture();
    let missing = isolated()
        .args(["--format=json", "build"])
        .output()
        .unwrap();
    assert_eq!(missing.status.code(), Some(2));
    let value = document(&missing);
    assert_eq!(value["outcome"], "error");
    assert_eq!(value["diagnostic"]["code"], "E_ARGUMENT");
    assert!(value["artifacts"].as_array().unwrap().is_empty());
    assert!(value["rendered"].is_null());
    assert!(value["counts"].is_null());

    let repeated = isolated()
        .args([
            "--format",
            "json",
            "--format",
            "text",
            "build",
            "--source-root",
        ])
        .arg(&root)
        .args(["--output", "/private/tmp/cc-repeat", "--generate-only"])
        .output()
        .unwrap();
    assert_eq!(repeated.status.code(), Some(2));
    assert!(repeated.stdout.is_empty());
    assert!(!repeated.stderr.is_empty());

    let invalid = isolated()
        .args(["--format=bogus", "build"])
        .output()
        .unwrap();
    assert_eq!(invalid.status.code(), Some(2));
    assert!(invalid.stdout.is_empty());
    assert!(!invalid.stderr.is_empty());

    let missing_value = isolated().args(["--format", "build"]).output().unwrap();
    assert_eq!(missing_value.status.code(), Some(2));
    assert!(missing_value.stdout.is_empty());

    let after_delimiter = isolated()
        .args(["build", "--source-root"])
        .arg(&root)
        .args([
            "--output",
            "/private/tmp/cc-delimiter",
            "--generate-only",
            "--",
            "--format=json",
        ])
        .output()
        .unwrap();
    assert_eq!(after_delimiter.status.code(), Some(2));
    assert!(after_delimiter.stdout.is_empty());

    let help = isolated()
        .args(["--format=json", "--help"])
        .output()
        .unwrap();
    assert!(help.status.success());
    assert!(String::from_utf8_lossy(&help.stdout).contains("Usage: problemarium"));
}

#[test]
fn config_overlays_preserve_false_zero_empty_arrays_and_quoted_environment_text() {
    let (_temp, root) = fixture();
    let config = root.join("custom.toml");
    write_config(
        &config,
        "[logging]\ncoloured = true\n[collections.main]\nscript_extensions = []\n",
    );
    let output_parent = tempfile::tempdir().unwrap();
    let output_path = output_parent.path().join("book");
    let mut command = isolated();
    command
        .args(["--format=json", "build", "--source-root"])
        .arg(&root)
        .arg("--output")
        .arg(&output_path)
        .arg("--config")
        .arg(&config)
        .arg("--generate-only")
        .env("PROBLEMARIUM_LOGGING_COLOURED", "false")
        .env("PROBLEMARIUM_RENDER_PDFLATEX", "quote'\nsecond line");
    let result = command.output().unwrap();
    assert!(
        result.status.success(),
        "{}",
        String::from_utf8_lossy(&result.stderr)
    );
    let value = document(&result);
    assert_eq!(value["counts"]["attachments"], 0);
    let record: Value =
        serde_json::from_slice(&fs::read(output_path.join("build-record.json")).unwrap()).unwrap();
    assert!(
        record["tools"]["rustc"]
            .as_str()
            .is_some_and(|value| value.starts_with("rustc "))
    );
    assert!(record["tools"]["pdflatex"].is_null());
    assert_eq!(record["effective_config"]["logging"]["coloured"], false);
    assert_eq!(
        record["effective_config"]["render"]["pdflatex"],
        "quote'\nsecond line"
    );

    let zero_parent = tempfile::tempdir().unwrap();
    let zero = isolated()
        .args(["--format=json", "build", "--source-root"])
        .arg(&root)
        .arg("--output")
        .arg(zero_parent.path().join("book"))
        .arg("--generate-only")
        .env("PROBLEMARIUM_RENDER_PASSES", "0")
        .output()
        .unwrap();
    assert_eq!(zero.status.code(), Some(1));
    assert_eq!(document(&zero)["diagnostic"]["code"], "E_CONFIG");
    assert!(document(&zero)["counts"].is_null());
}

#[test]
fn config_sources_overlay_in_order_with_cwd_file_and_source_anchored_paths() {
    let (_temp, root) = fixture();
    write_config(
        &root.join("problemarium.toml"),
        "[render]\npdflatex = 'optional-file-engine'\npasses = 3\n[logging]\nlevel = 'warn'\n",
    );
    let working = tempfile::tempdir().unwrap();
    write_config(
        &working.path().join("relative.toml"),
        "[render]\npdflatex = 'explicit-file-engine'\npasses = 1\n[logging]\nlevel = 'debug'\n",
    );
    let output_parent = tempfile::tempdir().unwrap();
    let output_path = output_parent.path().join("layered");
    let result = isolated()
        .current_dir(working.path())
        .args(["--format=json", "build", "--source-root"])
        .arg(&root)
        .args([
            "--config",
            "relative.toml",
            "--pdflatex",
            "cli-engine",
            "--output",
        ])
        .arg(&output_path)
        .arg("--generate-only")
        .env("PROBLEMARIUM_RENDER_PDFLATEX", "environment-engine")
        .env("PROBLEMARIUM_RENDER_PASSES", "2")
        .env("PROBLEMARIUM_LOGGING_LEVEL", "error")
        .output()
        .unwrap();
    assert!(
        result.status.success(),
        "{}",
        String::from_utf8_lossy(&result.stderr)
    );
    let record: Value =
        serde_json::from_slice(&fs::read(output_path.join("build-record.json")).unwrap()).unwrap();
    assert_eq!(
        record["effective_config"]["render"]["pdflatex"],
        "cli-engine"
    );
    assert_eq!(record["effective_config"]["render"]["passes"], 2);
    assert_eq!(record["effective_config"]["logging"]["level"], "error");
    assert_eq!(
        record["effective_config"]["collection_settings"]["root"],
        "Problems"
    );

    let empty_parent = tempfile::tempdir().unwrap();
    let empty = isolated()
        .args(["--format=json", "build", "--source-root"])
        .arg(&root)
        .arg("--output")
        .arg(empty_parent.path().join("empty-engine"))
        .arg("--generate-only")
        .env("PROBLEMARIUM_RENDER_PDFLATEX", "")
        .output()
        .unwrap();
    assert!(empty.status.success());
    let empty_record: Value = serde_json::from_slice(
        &fs::read(empty_parent.path().join("empty-engine/build-record.json")).unwrap(),
    )
    .unwrap();
    assert_eq!(empty_record["effective_config"]["render"]["pdflatex"], "");
}

#[test]
fn unknown_configuration_names_fail_but_unrelated_non_utf8_environment_is_ignored() {
    let (_temp, root) = fixture();
    let unknown_parent = tempfile::tempdir().unwrap();
    let unknown = isolated()
        .args(["--format=json", "build", "--source-root"])
        .arg(&root)
        .arg("--output")
        .arg(unknown_parent.path().join("book"))
        .arg("--generate-only")
        .env("PROBLEMARIUM_NOT_SUPPORTED", "x")
        .output()
        .unwrap();
    assert_eq!(unknown.status.code(), Some(1));
    assert_eq!(document(&unknown)["diagnostic"]["code"], "E_CONFIG");

    #[cfg(unix)]
    {
        use std::ffi::OsStr;
        use std::os::unix::ffi::OsStrExt;
        let output_parent = tempfile::tempdir().unwrap();
        let mut command = isolated();
        command
            .args(["--format=json", "build", "--source-root"])
            .arg(&root)
            .arg("--output")
            .arg(output_parent.path().join("book"))
            .arg("--generate-only")
            .env(
                OsStr::from_bytes(b"CC_UNRELATED_NONUTF8"),
                OsStr::from_bytes(b"\xff"),
            );
        let result = command.output().unwrap();
        assert!(
            result.status.success(),
            "{}",
            String::from_utf8_lossy(&result.stderr)
        );

        let supported_parent = tempfile::tempdir().unwrap();
        let supported = isolated()
            .args(["--format=json", "build", "--source-root"])
            .arg(&root)
            .arg("--output")
            .arg(supported_parent.path().join("book"))
            .arg("--generate-only")
            .env(
                OsStr::new("PROBLEMARIUM_RENDER_PASSES"),
                OsStr::from_bytes(b"\xff"),
            )
            .output()
            .unwrap();
        assert_eq!(supported.status.code(), Some(1));
        assert_eq!(document(&supported)["diagnostic"]["code"], "E_ENCODING");

        let source_parent = tempfile::tempdir().unwrap();
        let non_utf8_root = source_parent.path().join(OsStr::from_bytes(b"source-\xff"));
        let non_utf8 = isolated()
            .args(["--format=json", "build", "--source-root"])
            .arg(&non_utf8_root)
            .arg("--output")
            .arg(source_parent.path().join("book"))
            .arg("--generate-only")
            .output()
            .unwrap();
        assert_eq!(non_utf8.status.code(), Some(1));
        let error = document(&non_utf8);
        assert_eq!(error["diagnostic"]["code"], "E_ENCODING");
        assert_eq!(error["diagnostic"]["path"], Value::Null);
        assert!(
            error["diagnostic"]["path_bytes_hex"]
                .as_str()
                .unwrap()
                .ends_with("736f757263652dff")
        );
    }
}

#[test]
fn output_containment_resolves_symlinks_before_parent_components() {
    let (_temp, root) = fixture();
    let outside = tempfile::tempdir().unwrap();
    let link = outside.path().join("link");
    #[cfg(unix)]
    std::os::unix::fs::symlink(root.join("Problems/01-1st-Order-Systems"), &link).unwrap();
    let target = link.join("..").join("new-product");
    let result = isolated()
        .args(["--format=json", "build", "--source-root"])
        .arg(&root)
        .arg("--output")
        .arg(&target)
        .arg("--generate-only")
        .output()
        .unwrap();
    assert_eq!(result.status.code(), Some(2));
    let value = document(&result);
    assert_eq!(value["diagnostic"]["code"], "E_ARGUMENT");
    assert!(!root.join("Problems/new-product").exists());
    assert!(!outside.path().join("new-product").exists());
}

#[test]
fn missing_explicit_config_and_existing_output_have_structured_failures() {
    let (_temp, root) = fixture();
    let missing_parent = tempfile::tempdir().unwrap();
    let missing_config = isolated()
        .args(["--format=json", "build", "--source-root"])
        .arg(&root)
        .arg("--output")
        .arg(missing_parent.path().join("book"))
        .arg("--config")
        .arg(root.join("absent.toml"))
        .output()
        .unwrap();
    assert_eq!(missing_config.status.code(), Some(1));
    assert_eq!(document(&missing_config)["diagnostic"]["code"], "E_CONFIG");

    let existing = tempfile::tempdir().unwrap();
    let result = isolated()
        .args(["--format=json", "build", "--source-root"])
        .arg(&root)
        .arg("--output")
        .arg(existing.path())
        .arg("--generate-only")
        .output()
        .unwrap();
    assert_eq!(result.status.code(), Some(1));
    assert_eq!(document(&result)["diagnostic"]["code"], "E_OUTPUT_EXISTS");
}
