#![forbid(unsafe_code)]
#![allow(clippy::unwrap_used)]

mod common;

use common::{cli, fixture, write_config, write_executable};
use serde_json::Value;
use std::fs;
use std::path::{Path, PathBuf};
use std::process::{Command, Output, Stdio};
use std::thread;
use std::time::{Duration, Instant};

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

fn readiness_tools(directory: &Path) -> (PathBuf, PathBuf) {
    let pdflatex = directory.join("pdflatex");
    let kpsewhich = directory.join("kpsewhich");
    write_executable(
        &pdflatex,
        "#!/bin/sh\nif [ \"$1\" = \"--version\" ]; then if [ \"$RECORD_CWD\" = 1 ]; then pwd -P > \"$RACE_DIR/tex-cwd\"; fi; printf 'pdfTeX fixture 1.0\\n'; exit 0; fi\nexit 9\n",
    );
    write_executable(
        &kpsewhich,
        "#!/bin/sh\nif [ \"$RECORD_CWD\" = 1 ]; then pwd -P >> \"$RACE_DIR/query-cwd\"; fi\nprintf '/fixture/texmf/%s\\n' \"$1\"\n",
    );
    (pdflatex, kpsewhich)
}

fn tree_bytes(root: &Path) -> std::collections::BTreeMap<String, Vec<u8>> {
    fn visit(root: &Path, current: &Path, rows: &mut std::collections::BTreeMap<String, Vec<u8>>) {
        for entry in fs::read_dir(current).unwrap() {
            let path = entry.unwrap().path();
            if path.is_dir() {
                visit(root, &path, rows);
            } else {
                rows.insert(
                    path.strip_prefix(root)
                        .unwrap()
                        .to_string_lossy()
                        .into_owned(),
                    fs::read(path).unwrap(),
                );
            }
        }
    }
    let mut rows = std::collections::BTreeMap::new();
    visit(root, root, &mut rows);
    rows
}

#[test]
fn check_queries_readiness_without_publishing_or_mutating_selected_source() {
    let (_temp, root) = fixture();
    let tools = tempfile::tempdir().unwrap();
    let (pdflatex, _) = readiness_tools(tools.path());
    let race = tempfile::tempdir().unwrap();
    let before = tree_bytes(&root);
    let result = isolated()
        .args(["--format=json", "check", "--source-root"])
        .arg(&root)
        .arg("--pdflatex")
        .arg(&pdflatex)
        .env("RACE_DIR", race.path())
        .env("RECORD_CWD", "1")
        .output()
        .unwrap();
    assert!(
        result.status.success(),
        "{}",
        String::from_utf8_lossy(&result.stderr)
    );
    let value = document(&result);
    assert_eq!(value["operation"], "check");
    assert_eq!(value["outcome"], "success");
    assert_eq!(value["collection"], "main");
    assert_eq!(value["ready"], true);
    assert_eq!(value["rendered"], false);
    assert!(value["output"].is_null());
    assert_eq!(value["artifacts"], serde_json::json!([]));
    assert_eq!(
        value["counts"],
        serde_json::json!({"topics":2,"problems":2,"attachments":1})
    );
    assert_eq!(
        value["environment"]["pdflatex"],
        fs::canonicalize(pdflatex.parent().unwrap())
            .unwrap()
            .join(pdflatex.file_name().unwrap())
            .to_string_lossy()
            .as_ref()
    );
    assert_eq!(value["environment"]["tex_version"], "pdfTeX fixture 1.0");
    assert_eq!(
        value["environment"]["packages"],
        serde_json::json!([
            "geometry.sty",
            "graphicx.sty",
            "amssymb.sty",
            "verbatim.sty",
            "float.sty",
            "amsmath.sty",
            "hyperref.sty"
        ])
    );
    assert_eq!(before, tree_bytes(&root));
    assert_eq!(
        fs::read_to_string(race.path().join("tex-cwd"))
            .unwrap()
            .trim(),
        "/"
    );
    assert_eq!(
        fs::read_to_string(race.path().join("query-cwd"))
            .unwrap()
            .lines()
            .collect::<Vec<_>>(),
        vec!["/"; 7]
    );
}

#[test]
fn check_uses_path_candidate_and_names_packages_in_text_output() {
    let (_temp, root) = fixture();
    let tools = tempfile::tempdir().unwrap();
    readiness_tools(tools.path());
    let result = isolated()
        .args(["check", "--source-root"])
        .arg(&root)
        .args(["--pdflatex", "pdflatex"])
        .env("PATH", tools.path())
        .output()
        .unwrap();
    assert!(
        result.status.success(),
        "{}",
        String::from_utf8_lossy(&result.stderr)
    );
    let text = String::from_utf8(result.stdout).unwrap();
    assert!(text.contains("Ready to build main"));
    assert!(text.contains("geometry.sty"));
    assert!(text.contains("hyperref.sty"));
    assert!(text.contains("ready=true"));
}

#[test]
fn check_shares_config_file_environment_and_cli_tool_precedence() {
    let (_temp, root) = fixture();
    let working = tempfile::tempdir().unwrap();
    let file_tools = tempfile::tempdir().unwrap();
    let env_tools = tempfile::tempdir().unwrap();
    let cli_tools = tempfile::tempdir().unwrap();
    for (directory, version) in [
        (file_tools.path(), "file engine"),
        (env_tools.path(), "environment engine"),
        (cli_tools.path(), "command-line engine"),
    ] {
        write_executable(
            &directory.join("pdflatex"),
            &format!(
                "#!/bin/sh\nif [ \"$1\" = \"--version\" ]; then echo 'pdfTeX {version}'; exit 0; fi\nexit 9\n"
            ),
        );
        write_executable(
            &directory.join("kpsewhich"),
            "#!/bin/sh\nprintf '/fixture/%s\\n' \"$1\"\n",
        );
    }
    write_config(
        &working.path().join("relative.toml"),
        &format!(
            "[render]\npdflatex = '{}'\n",
            file_tools.path().join("pdflatex").display()
        ),
    );

    for (environment, command_line, expected) in [
        (None, None, "file engine"),
        (
            Some(env_tools.path().join("pdflatex")),
            None,
            "environment engine",
        ),
        (
            Some(env_tools.path().join("pdflatex")),
            Some(cli_tools.path().join("pdflatex")),
            "command-line engine",
        ),
    ] {
        let mut command = isolated();
        command
            .current_dir(working.path())
            .args(["--format=json", "check", "--source-root"])
            .arg(&root)
            .args(["--config", "relative.toml"]);
        if let Some(path) = environment {
            command.env("PROBLEMARIUM_RENDER_PDFLATEX", path);
        }
        if let Some(path) = command_line {
            command.arg("--pdflatex").arg(path);
        }
        let result = command.output().unwrap();
        assert!(
            result.status.success(),
            "{}",
            String::from_utf8_lossy(&result.stderr)
        );
        let value = document(&result);
        assert_eq!(value["operation"], "check");
        assert_eq!(
            value["environment"]["tex_version"],
            format!("pdfTeX {expected}")
        );
    }
}

#[cfg(target_os = "macos")]
#[test]
fn macos_bare_pdflatex_falls_back_after_path_search() {
    let (_temp, root) = fixture();
    let missing_path = tempfile::tempdir().unwrap();
    let fallback = Path::new("/Library/TeX/texbin");
    assert!(
        fallback.join("pdflatex").is_file(),
        "Mac TeX is a required local gate"
    );
    assert!(
        fallback.join("kpsewhich").is_file(),
        "kpsewhich is beside Mac TeX"
    );
    let result = isolated()
        .args(["--format=json", "check", "--source-root"])
        .arg(&root)
        .args(["--pdflatex", "pdflatex"])
        .env("PATH", missing_path.path())
        .output()
        .unwrap();
    assert!(
        result.status.success(),
        "{}",
        String::from_utf8_lossy(&result.stderr)
    );
    let value = document(&result);
    let physical_fallback = fs::canonicalize(fallback).unwrap();
    assert_eq!(
        Path::new(value["environment"]["pdflatex"].as_str().unwrap()).parent(),
        Some(physical_fallback.as_path())
    );
}

#[test]
fn check_failures_keep_check_envelope_and_reject_build_only_arguments() {
    let (_temp, root) = fixture();
    let tools = tempfile::tempdir().unwrap();
    let (pdflatex, kpsewhich) = readiness_tools(tools.path());
    write_executable(
        &pdflatex,
        "#!/bin/sh\nprintf 'diagnostic only\\n' >&2\nexit 0\n",
    );
    let empty_version = isolated()
        .args(["--format=json", "check", "--source-root"])
        .arg(&root)
        .arg("--pdflatex")
        .arg(&pdflatex)
        .output()
        .unwrap();
    assert_eq!(empty_version.status.code(), Some(1));
    let error = document(&empty_version);
    assert_eq!(error["operation"], "check");
    assert_eq!(error["outcome"], "error");
    assert_eq!(error["ready"], false);
    assert!(error["environment"].is_null());
    assert!(error["output"].is_null());
    assert_eq!(error["artifacts"], serde_json::json!([]));
    assert!(error["counts"].is_object());
    assert_eq!(error["diagnostic"]["code"], "E_RENDER");
    assert!(
        error["diagnostic"]["message"]
            .as_str()
            .unwrap()
            .contains("empty stdout")
    );

    write_executable(
        &pdflatex,
        "#!/bin/sh\nif [ \"$1\" = \"--version\" ]; then echo 'pdfTeX fixture'; exit 0; fi\nexit 9\n",
    );
    write_executable(&kpsewhich, "#!/bin/sh\nexit 0\n");
    let empty_package = isolated()
        .args(["--format=json", "check", "--source-root"])
        .arg(&root)
        .arg("--pdflatex")
        .arg(&pdflatex)
        .output()
        .unwrap();
    assert_eq!(empty_package.status.code(), Some(1));
    let error = document(&empty_package);
    assert_eq!(error["operation"], "check");
    assert!(
        error["diagnostic"]["message"]
            .as_str()
            .unwrap()
            .contains("geometry.sty")
    );

    for arguments in [
        vec!["--format=json", "check", "--output", "forbidden"],
        vec!["--format=json", "check", "--generate-only"],
        vec!["--format=json", "check", "--unknown"],
    ] {
        let result = isolated().args(arguments).output().unwrap();
        assert_eq!(result.status.code(), Some(2));
        let error = document(&result);
        assert_eq!(error["operation"], "check");
        assert_eq!(error["ready"], false);
        assert!(error["environment"].is_null());
        assert!(error["counts"].is_null());
    }
}

#[test]
fn check_names_missing_kpsewhich_and_nonzero_package_queries() {
    let (_temp, root) = fixture();
    let tools = tempfile::tempdir().unwrap();
    let pdflatex = tools.path().join("pdflatex");
    let missing_engine = isolated()
        .args(["--format=json", "check", "--source-root"])
        .arg(&root)
        .arg("--pdflatex")
        .arg(tools.path().join("missing-pdflatex"))
        .output()
        .unwrap();
    assert_eq!(missing_engine.status.code(), Some(1));
    assert_eq!(document(&missing_engine)["diagnostic"]["code"], "E_RENDER");
    write_executable(
        &pdflatex,
        "#!/bin/sh\nif [ \"$1\" = \"--version\" ]; then echo 'pdfTeX fixture'; exit 0; fi\nexit 9\n",
    );
    let missing = isolated()
        .args(["--format=json", "check", "--source-root"])
        .arg(&root)
        .arg("--pdflatex")
        .arg(&pdflatex)
        .output()
        .unwrap();
    assert_eq!(missing.status.code(), Some(1));
    let error = document(&missing);
    assert_eq!(error["operation"], "check");
    assert_eq!(error["diagnostic"]["code"], "E_RENDER");
    assert!(
        error["diagnostic"]["message"]
            .as_str()
            .unwrap()
            .contains("kpsewhich")
    );

    write_executable(
        &tools.path().join("kpsewhich"),
        "#!/bin/sh\nif [ \"$1\" = \"amsmath.sty\" ]; then echo 'fixture package missing' >&2; exit 1; fi\nprintf '/fixture/%s\\n' \"$1\"\n",
    );
    let failed_package = isolated()
        .args(["--format=json", "check", "--source-root"])
        .arg(&root)
        .arg("--pdflatex")
        .arg(&pdflatex)
        .output()
        .unwrap();
    assert_eq!(failed_package.status.code(), Some(1));
    let error = document(&failed_package);
    assert_eq!(error["operation"], "check");
    assert_eq!(error["diagnostic"]["code"], "E_RENDER");
    assert!(
        error["diagnostic"]["message"]
            .as_str()
            .unwrap()
            .contains("amsmath.sty")
    );
    assert!(
        error["diagnostic"]["message"]
            .as_str()
            .unwrap()
            .contains("fixture package missing")
    );
}

#[test]
fn check_drains_large_stdout_and_stderr_while_returning_the_version_line() {
    let (_temp, root) = fixture();
    let tools = tempfile::tempdir().unwrap();
    let pdflatex = tools.path().join("pdflatex");
    let kpsewhich = tools.path().join("kpsewhich");
    write_executable(
        &pdflatex,
        "#!/bin/sh\nif [ \"$1\" = \"--version\" ]; then\n  echo 'pdfTeX large-output fixture'\n  i=0; while [ $i -lt 3000 ]; do printf 'version-stream-padding-012345678901234567890123456789\\n'; printf 'diagnostic-stream-padding-012345678901234567890123456789\\n' >&2; i=$((i+1)); done\n  exit 0\nfi\nexit 9\n",
    );
    write_executable(
        &kpsewhich,
        "#!/bin/sh\nprintf '/fixture/%s\\n' \"$1\"\ni=0; while [ $i -lt 3000 ]; do printf 'package-stream-padding-012345678901234567890123456789\\n'; printf 'lookup-diagnostic-padding-012345678901234567890123456789\\n' >&2; i=$((i+1)); done\n",
    );
    let result = isolated()
        .args(["--format=json", "check", "--source-root"])
        .arg(&root)
        .arg("--pdflatex")
        .arg(&pdflatex)
        .output()
        .unwrap();
    assert!(
        result.status.success(),
        "{}",
        String::from_utf8_lossy(&result.stderr)
    );
    let value = document(&result);
    assert_eq!(
        value["environment"]["tex_version"],
        "pdfTeX large-output fixture"
    );
}

#[test]
fn check_rejects_undefined_cp1252_header_bytes_before_tool_queries() {
    let (_temp, root) = fixture();
    let header = root.join("books/main/ArchiveHeader.tex");
    let mut bytes = fs::read(&header).unwrap();
    bytes.push(0x81);
    fs::write(&header, bytes).unwrap();
    let tools = tempfile::tempdir().unwrap();
    let (pdflatex, _) = readiness_tools(tools.path());
    let before = tree_bytes(&root);
    let result = isolated()
        .args(["--format=json", "check", "--source-root"])
        .arg(&root)
        .arg("--pdflatex")
        .arg(&pdflatex)
        .output()
        .unwrap();
    assert_eq!(result.status.code(), Some(1));
    let error = document(&result);
    assert_eq!(error["operation"], "check");
    assert_eq!(error["diagnostic"]["code"], "E_ENCODING");
    assert!(
        error["diagnostic"]["message"]
            .as_str()
            .unwrap()
            .contains("0x81")
    );
    assert_eq!(before, tree_bytes(&root));
}

#[test]
fn check_reports_selected_source_changes_during_tool_probes() {
    let (_temp, root) = fixture();
    let tools = tempfile::tempdir().unwrap();
    let race = tempfile::tempdir().unwrap();
    let pdflatex = tools.path().join("pdflatex");
    let kpsewhich = tools.path().join("kpsewhich");
    write_executable(
        &pdflatex,
        "#!/bin/sh\nif [ \"$1\" = \"--version\" ]; then touch \"$RACE_DIR/ready\"; while [ ! -f \"$RACE_DIR/go\" ]; do sleep 0.02; done; echo 'pdfTeX fixture'; exit 0; fi\nexit 9\n",
    );
    write_executable(&kpsewhich, "#!/bin/sh\nprintf '/fixture/%s\\n' \"$1\"\n");
    let mut command = Command::new(env!("CARGO_BIN_EXE_problemarium"));
    command
        .args(["--format=json", "check", "--source-root"])
        .arg(&root)
        .arg("--pdflatex")
        .arg(&pdflatex)
        .env("RACE_DIR", race.path())
        .stdout(Stdio::piped())
        .stderr(Stdio::piped());
    for name in [
        "PROBLEMARIUM_RENDER_PDFLATEX",
        "PROBLEMARIUM_RENDER_PASSES",
        "PROBLEMARIUM_LOGGING_LEVEL",
        "PROBLEMARIUM_LOGGING_COLOURED",
    ] {
        command.env_remove(name);
    }
    let mut child = command.spawn().unwrap();
    let deadline = Instant::now() + Duration::from_secs(15);
    while !race.path().join("ready").exists() {
        assert!(Instant::now() < deadline, "version probe barrier reached");
        assert!(child.try_wait().unwrap().is_none());
        thread::sleep(Duration::from_millis(10));
    }
    let source = root.join(common::PROBLEM_REL);
    let original = fs::read(&source).unwrap();
    let changed = [original.as_slice(), b"\n% changed during readiness check\n"].concat();
    fs::write(&source, &changed).unwrap();
    fs::write(race.path().join("go"), b"go").unwrap();
    let result = child.wait_with_output().unwrap();
    assert_eq!(result.status.code(), Some(1));
    let error = document(&result);
    assert_eq!(error["operation"], "check");
    assert_eq!(error["ready"], false);
    assert_eq!(error["diagnostic"]["code"], "E_SOURCE_CHANGED");
    assert_eq!(fs::read(source).unwrap(), changed);
}

#[test]
fn builds_subtree_is_the_only_allowed_physical_local_output() {
    let (_temp, root) = fixture();
    let local = root.join("builds/local output with spaces");
    let selected_before = tree_bytes(&root.join("Problems"));
    let templates_before = tree_bytes(&root.join("books/main"));
    let result = isolated()
        .current_dir(&root)
        .args(["--format=json", "build", "--source-root"])
        .arg(&root)
        .arg("--output")
        .arg("builds/local output with spaces")
        .arg("--generate-only")
        .output()
        .unwrap();
    assert!(
        result.status.success(),
        "{}",
        String::from_utf8_lossy(&result.stdout)
    );
    assert!(local.join("build-record.json").is_file());
    assert_eq!(selected_before, tree_bytes(&root.join("Problems")));
    assert_eq!(templates_before, tree_bytes(&root.join("books/main")));

    for (relative, expected_status, expected_code, expected_exists) in [
        (".", 1, "E_OUTPUT_EXISTS", true),
        ("builds", 2, "E_ARGUMENT", false),
        ("builds-other/book", 2, "E_ARGUMENT", false),
        ("other/book", 2, "E_ARGUMENT", false),
    ] {
        let (_temp, negative_root) = fixture();
        let output_path = negative_root.join(relative);
        let result = isolated()
            .args(["--format=json", "build", "--source-root"])
            .arg(&negative_root)
            .arg("--output")
            .arg(&output_path)
            .arg("--generate-only")
            .output()
            .unwrap();
        assert_eq!(result.status.code(), Some(expected_status), "{relative}");
        assert_eq!(
            document(&result)["diagnostic"]["code"],
            expected_code,
            "{relative}"
        );
        assert_eq!(
            output_path.exists(),
            expected_exists,
            "{relative} was changed"
        );
    }
}

#[cfg(unix)]
#[test]
fn local_builds_output_rejects_dotdot_and_source_directed_symlinks() {
    use std::os::unix::fs::symlink;

    let (_temp, root) = fixture();
    let dotdot = root.join("builds/../Problems/new-product");
    let result = isolated()
        .args(["--format=json", "build", "--source-root"])
        .arg(&root)
        .arg("--output")
        .arg(&dotdot)
        .arg("--generate-only")
        .output()
        .unwrap();
    assert_eq!(result.status.code(), Some(2));
    assert_eq!(document(&result)["diagnostic"]["code"], "E_ARGUMENT");
    assert!(!root.join("Problems/new-product").exists());

    symlink(
        root.join("Problems/01-1st-Order-Systems"),
        root.join("builds"),
    )
    .unwrap();
    let linked = root.join("builds/003-Linked-Output");
    let result = isolated()
        .args(["--format=json", "build", "--source-root"])
        .arg(&root)
        .arg("--output")
        .arg(&linked)
        .arg("--generate-only")
        .output()
        .unwrap();
    assert_eq!(result.status.code(), Some(2));
    assert_eq!(document(&result)["diagnostic"]["code"], "E_ARGUMENT");
    assert!(
        !root
            .join("Problems/01-1st-Order-Systems/003-Linked-Output")
            .exists()
    );
}

#[test]
fn local_output_cannot_overlap_selected_collection_or_template_roots() {
    let (_temp, root) = fixture();
    let config = root.join("overlap.toml");
    write_config(&config, "[collections.main]\nroot = 'builds/input'\n");
    let collection_target = root.join("builds/input/output");
    let result = isolated()
        .args(["--format=json", "build", "--source-root"])
        .arg(&root)
        .arg("--config")
        .arg(&config)
        .arg("--output")
        .arg(&collection_target)
        .arg("--generate-only")
        .output()
        .unwrap();
    assert_eq!(result.status.code(), Some(2));
    assert_eq!(document(&result)["diagnostic"]["code"], "E_ARGUMENT");
    assert!(!root.join("builds").exists());

    let template_root = root.join("builds/templates");
    fs::create_dir_all(&template_root).unwrap();
    fs::copy(
        root.join("books/main/ArchiveHeader.tex"),
        template_root.join("ArchiveHeader.tex"),
    )
    .unwrap();
    fs::copy(
        root.join("books/main/nosolution.tex"),
        template_root.join("nosolution.tex"),
    )
    .unwrap();
    write_config(
        &config,
        "[collections.main]\ntemplate_dirs = ['builds/templates']\n",
    );
    let template_target = template_root.join("output");
    let result = isolated()
        .args(["--format=json", "build", "--source-root"])
        .arg(&root)
        .arg("--config")
        .arg(&config)
        .arg("--output")
        .arg(&template_target)
        .arg("--generate-only")
        .output()
        .unwrap();
    assert_eq!(result.status.code(), Some(2));
    assert_eq!(document(&result)["diagnostic"]["code"], "E_ARGUMENT");
    assert!(!template_target.exists());
}

#[cfg(unix)]
#[test]
fn check_int_and_term_stop_the_owned_query_process_group() {
    for (signal, expected) in [("INT", 130), ("TERM", 143)] {
        let (_temp, root) = fixture();
        let tools = tempfile::tempdir().unwrap();
        let pdflatex = tools.path().join("pdflatex");
        let kpsewhich = tools.path().join("kpsewhich");
        let race = tools.path().join("race");
        fs::create_dir(&race).unwrap();
        write_executable(
            &pdflatex,
            "#!/bin/sh\nif [ \"$1\" = \"--version\" ]; then\n  sh -c 'trap \"\" TERM; echo $$ > \"$RACE_DIR/descendant\"; while :; do sleep 1; done' &\n  echo $! > \"$RACE_DIR/descendant\"\n  touch \"$RACE_DIR/ready\"\n  wait\nfi\nexit 9\n",
        );
        write_executable(&kpsewhich, "#!/bin/sh\nprintf '/fixture/%s\\n' \"$1\"\n");
        let mut command = Command::new(env!("CARGO_BIN_EXE_problemarium"));
        command
            .args(["--format=json", "check", "--source-root"])
            .arg(&root)
            .arg("--pdflatex")
            .arg(&pdflatex)
            .env("RACE_DIR", &race)
            .stdout(Stdio::piped())
            .stderr(Stdio::piped());
        for name in [
            "PROBLEMARIUM_RENDER_PDFLATEX",
            "PROBLEMARIUM_RENDER_PASSES",
            "PROBLEMARIUM_LOGGING_LEVEL",
            "PROBLEMARIUM_LOGGING_COLOURED",
        ] {
            command.env_remove(name);
        }
        let mut child = command.spawn().unwrap();
        let deadline = Instant::now() + Duration::from_secs(15);
        while !race.join("ready").exists() {
            assert!(Instant::now() < deadline, "query barrier reached");
            assert!(child.try_wait().unwrap().is_none());
            thread::sleep(Duration::from_millis(10));
        }
        let signal_result = Command::new("/bin/kill")
            .args([&format!("-{signal}"), &child.id().to_string()])
            .output()
            .unwrap();
        assert!(signal_result.status.success());
        let result = child.wait_with_output().unwrap();
        assert_eq!(result.status.code(), Some(expected));
        let value = document(&result);
        assert_eq!(value["operation"], "check");
        assert_eq!(value["diagnostic"]["code"], "E_CANCELLED");
        let descendant = fs::read_to_string(race.join("descendant")).unwrap();
        let descendant = descendant.trim();
        let deadline = Instant::now() + Duration::from_secs(5);
        loop {
            let running = Command::new("/bin/kill")
                .args(["-0", descendant])
                .output()
                .unwrap()
                .status
                .success();
            if !running {
                break;
            }
            assert!(
                Instant::now() < deadline,
                "query descendant {descendant} stopped"
            );
            thread::sleep(Duration::from_millis(20));
        }
    }
}

#[cfg(target_os = "linux")]
#[test]
fn check_reports_non_utf8_path_selected_from_path_without_panicking() {
    use std::ffi::{OsStr, OsString};
    use std::os::unix::ffi::{OsStrExt, OsStringExt};

    let (_temp, root) = fixture();
    let temp = tempfile::tempdir().unwrap();
    let raw_dir = temp.path().join(OsStr::from_bytes(b"tools-\xff"));
    fs::create_dir(&raw_dir).unwrap();
    write_executable(
        &raw_dir.join("pdflatex"),
        "#!/bin/sh\necho 'pdfTeX fixture'\n",
    );
    write_executable(
        &raw_dir.join("kpsewhich"),
        "#!/bin/sh\necho /fixture/package.sty\n",
    );
    let result = isolated()
        .args(["--format=json", "check", "--source-root"])
        .arg(&root)
        .args(["--pdflatex", "pdflatex"])
        .env(
            "PATH",
            OsString::from_vec(raw_dir.as_os_str().as_bytes().to_vec()),
        )
        .output()
        .unwrap();
    assert_eq!(result.status.code(), Some(1));
    let error = document(&result);
    assert_eq!(error["operation"], "check");
    assert_eq!(error["diagnostic"]["code"], "E_ENCODING");
    assert!(error["diagnostic"]["path"].is_null());
    assert!(error["diagnostic"]["path_bytes_hex"].as_str().is_some());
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
