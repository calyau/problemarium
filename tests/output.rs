#![forbid(unsafe_code)]
#![allow(clippy::unwrap_used)]

mod common;

use common::{fixture, write_executable};
use serde_json::Value;
use sha2::{Digest, Sha256};
use std::fs;
#[cfg(target_os = "linux")]
use std::fs::File;
use std::path::{Path, PathBuf};
use std::process::{Command, Stdio};
use std::thread;
use std::time::{Duration, Instant};

#[test]
fn configured_inventory_collisions_fail_before_publication_but_renamed_paths_work() {
    let (_fixture_guard, root) = fixture();
    let temp = tempfile::tempdir().unwrap();

    for (name, inventory_path) in [
        ("driver", "archive/Archive.tex"),
        ("record", "build-record.json"),
    ] {
        let config = temp.path().join(format!("{name}.toml"));
        common::write_config(
            &config,
            &format!("[output]\ninventory = '{inventory_path}'\n"),
        );
        let output_path = temp.path().join(format!("collision-{name}"));
        let result = common::cli()
            .args(["--format=json", "build", "--source-root"])
            .arg(&root)
            .arg("--config")
            .arg(&config)
            .arg("--output")
            .arg(&output_path)
            .arg("--generate-only")
            .output()
            .unwrap();
        assert_eq!(result.status.code(), Some(1));
        let error: Value = serde_json::from_slice(&result.stdout).unwrap();
        assert_eq!(error["diagnostic"]["code"], "E_CONFIG");
        assert!(!output_path.exists());
    }

    let config = temp.path().join("renamed.toml");
    common::write_config(
        &config,
        "[output]\ndriver = 'archive/Generated.tex'\ninventory = 'manifests/collection.json'\n",
    );
    let output_path = temp.path().join("renamed");
    let result = common::cli()
        .args(["--format=json", "build", "--source-root"])
        .arg(&root)
        .arg("--config")
        .arg(&config)
        .arg("--output")
        .arg(&output_path)
        .arg("--generate-only")
        .output()
        .unwrap();
    assert!(
        result.status.success(),
        "{}",
        String::from_utf8_lossy(&result.stdout)
    );
    assert!(output_path.join("archive/Generated.tex").is_file());
    assert!(output_path.join("manifests/collection.json").is_file());
    assert!(output_path.join("build-record.json").is_file());
}

fn base_command(root: &Path, output: &Path, executable: &Path) -> Command {
    let mut command = Command::new(env!("CARGO_BIN_EXE_problemarium"));
    for key in [
        "PROBLEMARIUM_RENDER_PDFLATEX",
        "PROBLEMARIUM_RENDER_PASSES",
        "PROBLEMARIUM_LOGGING_LEVEL",
        "PROBLEMARIUM_LOGGING_COLOURED",
    ] {
        command.env_remove(key);
    }
    command
        .args(["--format=json", "build", "--source-root"])
        .arg(root)
        .arg("--output")
        .arg(output)
        .arg("--pdflatex")
        .arg(executable);
    command
}

fn readiness_executable(directory: &Path) -> PathBuf {
    let pdflatex = directory.join("pdflatex");
    write_executable(
        &pdflatex,
        "#!/bin/sh\nif [ \"$1\" = \"--version\" ]; then echo 'pdfTeX output-fixture'; exit 0; fi\nexit 9\n",
    );
    write_executable(
        &directory.join("kpsewhich"),
        "#!/bin/sh\nprintf '/fixture/%s\\n' \"$1\"\n",
    );
    pdflatex
}

fn wait_for_ready(directory: &Path, count: usize) -> Vec<PathBuf> {
    let deadline = Instant::now() + Duration::from_secs(15);
    loop {
        let mut ready: Vec<_> = fs::read_dir(directory)
            .unwrap()
            .filter_map(Result::ok)
            .map(|entry| entry.path())
            .filter(|path| {
                path.file_name()
                    .unwrap()
                    .to_string_lossy()
                    .starts_with("ready-")
            })
            .collect();
        ready.sort();
        if ready.len() >= count {
            return ready;
        }
        assert!(
            Instant::now() < deadline,
            "timed out waiting for {} renderer barriers",
            count
        );
        thread::sleep(Duration::from_millis(20));
    }
}

fn fixture_census(root: &Path) -> std::collections::BTreeMap<String, String> {
    fn visit(root: &Path, directory: &Path, rows: &mut std::collections::BTreeMap<String, String>) {
        let mut children: Vec<_> = fs::read_dir(directory)
            .unwrap()
            .map(|entry| entry.unwrap().path())
            .collect();
        children.sort();
        for path in children {
            let metadata = fs::symlink_metadata(&path).unwrap();
            let relative = path.strip_prefix(root).unwrap().to_string_lossy();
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
                rows.insert(relative.to_string(), format!("dir:{mode}:{modified}"));
                visit(root, &path, rows);
            } else if metadata.is_file() {
                let bytes = fs::read(&path).unwrap();
                rows.insert(
                    relative.to_string(),
                    format!(
                        "file:{mode}:{}:{modified}:{:x}",
                        bytes.len(),
                        Sha256::digest(bytes)
                    ),
                );
            } else if metadata.file_type().is_symlink() {
                rows.insert(
                    relative.to_string(),
                    format!("symlink:{mode}:{}", fs::read_link(&path).unwrap().display()),
                );
            }
        }
    }
    let mut rows = std::collections::BTreeMap::new();
    visit(root, root, &mut rows);
    rows
}

fn fake_waiting_tex(temp: &Path) -> PathBuf {
    let executable = temp.join("pdflatex");
    let script = r##"#!/bin/sh
if [ "$1" = "--version" ]; then echo 'pdflatex fixture 1.0'; exit 0; fi
stage=$(basename "$(dirname "$PWD")")
touch "$RACE_DIR/ready-$stage"
while [ ! -f "$RACE_DIR/go" ]; do sleep 0.02; done
sleep 0.15
printf 'not a real pdf, but nonempty for the publication-only test' > Archive.pdf
"##;
    write_executable(&executable, script);
    executable
}

#[test]
fn competing_builds_publish_at_most_one_complete_directory() {
    let (_fixture_guard, root) = fixture();
    let temp = tempfile::tempdir().unwrap();
    let race_dir = temp.path().join("barrier");
    fs::create_dir(&race_dir).unwrap();
    let executable = fake_waiting_tex(temp.path());
    let output_path = temp.path().join("published");
    let first = base_command(&root, &output_path, &executable)
        .env("RACE_DIR", &race_dir)
        .stdout(Stdio::piped())
        .stderr(Stdio::piped())
        .spawn()
        .unwrap();
    let second = base_command(&root, &output_path, &executable)
        .env("RACE_DIR", &race_dir)
        .stdout(Stdio::piped())
        .stderr(Stdio::piped())
        .spawn()
        .unwrap();
    wait_for_ready(&race_dir, 2);
    fs::write(race_dir.join("go"), b"go").unwrap();
    let a = first.wait_with_output().unwrap();
    let b = second.wait_with_output().unwrap();
    assert_ne!(
        a.status.success(),
        b.status.success(),
        "exactly one writer publishes"
    );
    let loser = if a.status.success() { &b } else { &a };
    assert_eq!(loser.status.code(), Some(1));
    let error: Value = serde_json::from_slice(&loser.stdout).unwrap();
    assert_eq!(error["diagnostic"]["code"], "E_OUTPUT_EXISTS");
    assert_eq!(error["diagnostic"]["stage"], "publication");
    assert!(
        error["retained_stage"]
            .as_str()
            .is_some_and(|path| Path::new(path).is_dir())
    );
    assert!(output_path.join("archive/Archive.pdf").is_file());
    assert!(output_path.join("build-record.json").is_file());
}

#[cfg(unix)]
#[test]
fn late_empty_and_sentinel_destinations_keep_identity_and_bytes() {
    use std::os::unix::fs::MetadataExt;

    let (_fixture_guard, root) = fixture();
    let temp = tempfile::tempdir().unwrap();
    let executable = fake_waiting_tex(temp.path());

    for kind in ["empty", "sentinel"] {
        let race_dir = temp.path().join(format!("race-{kind}"));
        fs::create_dir(&race_dir).unwrap();
        let output = temp.path().join(format!("late-{kind}"));
        let child = base_command(&root, &output, &executable)
            .env("RACE_DIR", &race_dir)
            .stdout(Stdio::piped())
            .stderr(Stdio::piped())
            .spawn()
            .unwrap();
        wait_for_ready(&race_dir, 1);

        fs::create_dir(&output).unwrap();
        let sentinel = if kind == "sentinel" {
            let path = output.join("keep.bin");
            fs::write(&path, b"pre-existing bytes survive").unwrap();
            Some((path, fs::read(output.join("keep.bin")).unwrap()))
        } else {
            None
        };
        let identity = fs::symlink_metadata(&output).unwrap();
        fs::write(race_dir.join("go"), b"go").unwrap();
        let result = child.wait_with_output().unwrap();
        assert_eq!(result.status.code(), Some(1));
        let error: Value = serde_json::from_slice(&result.stdout).unwrap();
        assert_eq!(error["diagnostic"]["code"], "E_OUTPUT_EXISTS");
        assert_eq!(error["artifacts"], serde_json::json!([]));
        let after = fs::symlink_metadata(&output).unwrap();
        assert_eq!((identity.dev(), identity.ino()), (after.dev(), after.ino()));
        if let Some((path, bytes)) = sentinel {
            assert_eq!(fs::read(path).unwrap(), bytes);
        } else {
            assert_eq!(fs::read_dir(&output).unwrap().count(), 0);
        }
    }
}

#[cfg(unix)]
#[test]
fn distinct_writers_publish_one_complete_unmixed_winner() {
    let (_guard_a, root_a) = fixture();
    let (_guard_b, root_b) = fixture();
    let temp = tempfile::tempdir().unwrap();
    let problem_b = root_b.join(common::PROBLEM_REL);
    let original = fs::read_to_string(&problem_b).unwrap();
    assert!(original.contains("Differential Equations 1"));
    fs::write(
        &problem_b,
        original.replace("Differential Equations 1", "Distinct Variant B"),
    )
    .unwrap();
    let executable = temp.path().join("pdflatex");
    write_executable(
        &executable,
        r##"#!/bin/sh
if [ "$1" = "--version" ]; then echo 'pdflatex distinct-writer fixture'; exit 0; fi
if grep -q 'Distinct Variant B' Archive.tex; then marker=B; else marker=A; fi
touch "$RACE_DIR/ready-$marker"
while [ ! -f "$RACE_DIR/go" ]; do sleep 0.02; done
printf 'pdf from variant %s' "$marker" > Archive.pdf
"##,
    );
    let race_dir = temp.path().join("barrier");
    fs::create_dir(&race_dir).unwrap();
    let output = temp.path().join("mixed-race");
    let first = base_command(&root_a, &output, &executable)
        .env("RACE_DIR", &race_dir)
        .stdout(Stdio::piped())
        .stderr(Stdio::piped())
        .spawn()
        .unwrap();
    let second = base_command(&root_b, &output, &executable)
        .env("RACE_DIR", &race_dir)
        .stdout(Stdio::piped())
        .stderr(Stdio::piped())
        .spawn()
        .unwrap();
    let deadline = Instant::now() + Duration::from_secs(15);
    while !(race_dir.join("ready-A").exists() && race_dir.join("ready-B").exists()) {
        assert!(
            Instant::now() < deadline,
            "both distinct renderers reach barrier"
        );
        thread::sleep(Duration::from_millis(20));
    }
    fs::write(race_dir.join("go"), b"go").unwrap();
    let result_a = first.wait_with_output().unwrap();
    let result_b = second.wait_with_output().unwrap();
    assert_ne!(result_a.status.success(), result_b.status.success());
    let driver = fs::read_to_string(output.join("archive/Archive.tex")).unwrap();
    let pdf = fs::read_to_string(output.join("archive/Archive.pdf")).unwrap();
    let record = fs::read_to_string(output.join("build-record.json")).unwrap();
    let inventory = fs::read_to_string(output.join("inventory.json")).unwrap();
    let winner = if driver.contains("Distinct Variant B") {
        "B"
    } else {
        "A"
    };
    assert!(
        pdf.contains(&format!("variant {winner}")),
        "pdf={pdf}, winner={winner}"
    );
    if winner == "B" {
        assert!(inventory.contains("Distinct Variant B"));
    } else {
        assert!(!inventory.contains("Distinct Variant B"));
    }
    assert!(record.contains("\"rendered\": true"));
}

#[cfg(unix)]
#[test]
fn source_change_during_render_is_reported_without_publication() {
    let (_fixture_guard, root) = fixture();
    let temp = tempfile::tempdir().unwrap();
    let race_dir = temp.path().join("render-barrier");
    fs::create_dir(&race_dir).unwrap();
    let executable = temp.path().join("pdflatex");
    write_executable(
        &executable,
        "#!/bin/sh\nif [ \"$1\" = \"--version\" ]; then touch \"$RACE_DIR/ready\"; while [ ! -f \"$RACE_DIR/go\" ]; do sleep 0.02; done; echo 'pdflatex source-change fixture'; exit 0; fi\nprintf 'fake pdf' > Archive.pdf\n",
    );
    let output = temp.path().join("source-changed");
    let mut child = base_command(&root, &output, &executable)
        .env("RACE_DIR", &race_dir)
        .stdout(Stdio::piped())
        .stderr(Stdio::piped())
        .spawn()
        .unwrap();
    let deadline = Instant::now() + Duration::from_secs(15);
    while !race_dir.join("ready").exists() {
        assert!(
            Instant::now() < deadline,
            "renderer version barrier reached"
        );
        assert!(child.try_wait().unwrap().is_none());
        thread::sleep(Duration::from_millis(10));
    }
    let source_file = root.join(common::PROBLEM_REL);
    let original = fs::read(&source_file).unwrap();
    let before = fixture_census(&root);
    fs::write(
        &source_file,
        [original.as_slice(), b"\n% changed during render\n"].concat(),
    )
    .unwrap();
    let after = fixture_census(&root);
    fs::write(race_dir.join("go"), b"go").unwrap();
    let result = child.wait_with_output().unwrap();
    assert_eq!(result.status.code(), Some(1));
    let error: Value = serde_json::from_slice(&result.stdout).unwrap();
    assert_eq!(error["diagnostic"]["code"], "E_SOURCE_CHANGED");
    assert_eq!(error["artifacts"], serde_json::json!([]));
    assert!(!output.exists());
    assert_ne!(before, after);
    assert_eq!(after, fixture_census(&root));
}

#[cfg(unix)]
#[test]
fn source_change_during_snapshot_copy_is_reported_without_publication() {
    let (_fixture_guard, root) = fixture();
    let temp = tempfile::tempdir().unwrap();
    let second_problem = root.join("Problems/10-Differential-Equations/001-diff-eq-1");
    for index in 0..500 {
        fs::write(
            second_problem.join(format!("copy-fill-{index:04}.bin")),
            b"copy barrier payload",
        )
        .unwrap();
    }
    let target = second_problem.join("zzz-copy-race.bin");
    fs::write(&target, b"original snapshot payload").unwrap();
    let output_parent = temp.path().join("output-parent");
    fs::create_dir(&output_parent).unwrap();
    let output = output_parent.join("copy-changed");
    let before = fixture_census(&root);
    let unused_renderer = temp.path().join("unused-pdflatex");
    let mut child = base_command(&root, &output, &unused_renderer)
        .arg("--generate-only")
        .stdout(Stdio::piped())
        .stderr(Stdio::piped())
        .spawn()
        .unwrap();
    let deadline = Instant::now() + Duration::from_secs(15);
    let copied_first_fill = loop {
        assert!(
            Instant::now() < deadline,
            "snapshot copy reached second problem"
        );
        assert!(
            child.try_wait().unwrap().is_none(),
            "build remains active during copy"
        );
        let stage = fs::read_dir(&output_parent)
            .unwrap()
            .filter_map(Result::ok)
            .map(|entry| entry.path())
            .find(|path| {
                path.file_name()
                    .unwrap()
                    .to_string_lossy()
                    .starts_with(".problemarium-build-")
            });
        if let Some(stage) = stage {
            let first_fill =
                stage.join("Problems/10-Differential-Equations/001-diff-eq-1/copy-fill-0000.bin");
            if first_fill.exists() {
                break first_fill;
            }
        }
        thread::sleep(Duration::from_millis(5));
    };
    assert_eq!(
        fs::read(copied_first_fill).unwrap(),
        b"copy barrier payload"
    );
    fs::write(&target, b"source changed after snapshot copying began").unwrap();
    let after = fixture_census(&root);
    let result = child.wait_with_output().unwrap();
    assert_eq!(result.status.code(), Some(1));
    let error: Value = serde_json::from_slice(&result.stdout).unwrap();
    assert_eq!(error["diagnostic"]["code"], "E_SOURCE_CHANGED");
    assert_eq!(error["diagnostic"]["stage"], "snapshot");
    assert_eq!(error["artifacts"], serde_json::json!([]));
    assert!(!output.exists());
    assert_ne!(before, after);
    assert_eq!(after, fixture_census(&root));
}

#[cfg(unix)]
#[test]
fn sigint_and_sigterm_during_renderer_version_stop_the_owned_group() {
    for (signal_name, expected_status) in [("INT", 130), ("TERM", 143)] {
        let (_fixture_guard, root) = fixture();
        let temp = tempfile::tempdir().unwrap();
        let race = temp.path().join("version-race");
        fs::create_dir(&race).unwrap();
        let pid_file = race.join("descendant.pid");
        let executable = temp.path().join("pdflatex");
        let script = format!(
            "#!/bin/sh\nif [ \"$1\" = \"--version\" ]; then\n  (trap '' TERM; exec sleep 100) &\n  child=$!\n  echo $child > '{}'\n  touch \"$RACE_DIR/ready\"\n  trap 'exit 0' TERM\n  wait $child\nfi\nexit 18\n",
            pid_file.display()
        );
        write_executable(&executable, &script);
        let output = temp.path().join("cancelled-version");
        let child = base_command(&root, &output, &executable)
            .env("RACE_DIR", &race)
            .stdout(Stdio::piped())
            .stderr(Stdio::piped())
            .spawn()
            .unwrap();
        let deadline = Instant::now() + Duration::from_secs(15);
        while !race.join("ready").exists() {
            assert!(Instant::now() < deadline, "version command reached barrier");
            thread::sleep(Duration::from_millis(10));
        }
        let descendant: i32 = fs::read_to_string(&pid_file)
            .unwrap()
            .trim()
            .parse()
            .unwrap();
        let signal = Command::new("kill")
            .args([&format!("-{signal_name}"), &child.id().to_string()])
            .status()
            .unwrap();
        assert!(signal.success());
        let result = child.wait_with_output().unwrap();
        assert_eq!(result.status.code(), Some(expected_status));
        let error: Value = serde_json::from_slice(&result.stdout).unwrap();
        assert_eq!(error["diagnostic"]["code"], "E_CANCELLED");
        assert!(!output.exists());
        assert_process_stopped(descendant);
    }
}

#[cfg(unix)]
#[test]
fn moved_stage_basename_replacement_never_publishes_or_writes_through_replacement() {
    let (_fixture_guard, root) = fixture();
    let temp = tempfile::tempdir().unwrap();

    for replacement in ["symlink", "directory"] {
        let case = temp.path().join(replacement);
        fs::create_dir(&case).unwrap();
        let parent = case.join("parent");
        fs::create_dir(&parent).unwrap();
        let race = case.join("race");
        fs::create_dir(&race).unwrap();
        let executable = case.join("pdflatex");
        write_executable(
            &executable,
            "#!/bin/sh\nif [ \"$1\" = \"--version\" ]; then\n  echo ready > \"$RACE_DIR/ready\"\n  while [ ! -e \"$RACE_DIR/release\" ]; do sleep 0.01; done\n  echo 'pdflatex stage replacement fixture'\n  exit 0\nfi\nprintf 'nonempty lifecycle pdf' > Archive.pdf\n",
        );
        let output = parent.join("completed");
        let mut child = base_command(&root, &output, &executable)
            .env("RACE_DIR", &race)
            .stdout(Stdio::piped())
            .stderr(Stdio::piped())
            .spawn()
            .unwrap();
        let deadline = Instant::now() + Duration::from_secs(15);
        while !race.join("ready").exists() {
            assert!(Instant::now() < deadline, "version barrier was not reached");
            assert!(
                child.try_wait().unwrap().is_none(),
                "CLI exited before version barrier"
            );
            thread::sleep(Duration::from_millis(10));
        }
        let stages: Vec<_> = fs::read_dir(&parent)
            .unwrap()
            .filter_map(Result::ok)
            .map(|entry| entry.path())
            .filter(|path| {
                path.file_name()
                    .unwrap()
                    .to_string_lossy()
                    .starts_with(".problemarium-build-")
            })
            .collect();
        assert_eq!(stages.len(), 1);
        let stage = &stages[0];
        let stage_name = stage.file_name().unwrap().to_owned();
        let moved = case.join("moved-stage");
        fs::rename(stage, &moved).unwrap();
        match replacement {
            "symlink" => std::os::unix::fs::symlink(&root, parent.join(&stage_name)).unwrap(),
            "directory" => fs::create_dir(parent.join(&stage_name)).unwrap(),
            _ => unreachable!(),
        }
        let before = fixture_census(&root);
        fs::write(race.join("release"), b"go").unwrap();
        let result = child.wait_with_output().unwrap();
        assert_eq!(result.status.code(), Some(1));
        let error: Value = serde_json::from_slice(&result.stdout).unwrap();
        assert_eq!(error["outcome"], "error");
        assert_eq!(error["diagnostic"]["code"], "E_IO");
        assert_eq!(error["artifacts"], serde_json::json!([]));
        assert!(!output.exists());
        let retained = PathBuf::from(error["retained_stage"].as_str().unwrap());
        assert_eq!(
            fs::canonicalize(retained).unwrap(),
            fs::canonicalize(&moved).unwrap()
        );
        assert_eq!(before, fixture_census(&root));
    }
}

#[cfg(unix)]
#[test]
fn output_parent_symlink_retarget_does_not_redirect_publication() {
    use std::os::unix::fs::symlink;
    let (_fixture_guard, root) = fixture();
    let temp = tempfile::tempdir().unwrap();
    let race_dir = temp.path().join("barrier");
    fs::create_dir(&race_dir).unwrap();
    let original_parent = temp.path().join("original");
    let replacement_parent = temp.path().join("replacement");
    fs::create_dir(&original_parent).unwrap();
    fs::create_dir(&replacement_parent).unwrap();
    let alias = temp.path().join("alias");
    symlink(&original_parent, &alias).unwrap();
    let executable = fake_waiting_tex(temp.path());
    let output_path = alias.join("published");
    let child = base_command(&root, &output_path, &executable)
        .env("RACE_DIR", &race_dir)
        .stdout(Stdio::piped())
        .stderr(Stdio::piped())
        .spawn()
        .unwrap();
    wait_for_ready(&race_dir, 1);
    fs::remove_file(&alias).unwrap();
    symlink(&replacement_parent, &alias).unwrap();
    fs::write(race_dir.join("go"), b"go").unwrap();
    let result = child.wait_with_output().unwrap();
    assert!(
        result.status.success(),
        "{}",
        String::from_utf8_lossy(&result.stdout)
    );
    assert!(
        original_parent
            .join("published/build-record.json")
            .is_file()
    );
    assert!(!replacement_parent.join("published").exists());
}

#[test]
fn missing_output_parent_is_created_without_changing_the_caller_directory() {
    let (_fixture_guard, root) = fixture();
    let temp = tempfile::tempdir().unwrap();
    let cwd = std::env::current_dir().unwrap();
    let parent = temp.path().join("new-parent/nested");
    let output = parent.join("published");
    let result = common::cli()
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
    assert!(parent.is_dir());
    assert!(output.join("build-record.json").is_file());
    assert_eq!(cwd, std::env::current_dir().unwrap());
}

#[cfg(unix)]
#[test]
fn cancellation_kills_term_ignoring_descendant_and_reaps_direct_renderer() {
    let (_fixture_guard, root) = fixture();
    let temp = tempfile::tempdir().unwrap();
    let child_pid_file = temp.path().join("descendant.pid");
    let executable = temp.path().join("pdflatex");
    let script = format!(
        "#!/bin/sh\nif [ \"$1\" = \"--version\" ]; then echo 'pdflatex fixture 1.0'; exit 0; fi\n(trap '' TERM; exec sleep 100) &\nchild=$!\necho $child > '{}'\ntrap 'exit 0' TERM\nwait $child\n",
        child_pid_file.display()
    );
    write_executable(&executable, &script);
    let output_path = temp.path().join("cancelled");
    let child = base_command(&root, &output_path, &executable)
        .stdout(Stdio::piped())
        .stderr(Stdio::piped())
        .spawn()
        .unwrap();
    let deadline = Instant::now() + Duration::from_secs(15);
    while !child_pid_file.exists() {
        assert!(
            Instant::now() < deadline,
            "renderer descendant did not start"
        );
        thread::sleep(Duration::from_millis(20));
    }
    let descendant: i32 = fs::read_to_string(child_pid_file)
        .unwrap()
        .trim()
        .parse()
        .unwrap();
    let signal = Command::new("kill")
        .args(["-TERM", &child.id().to_string()])
        .status()
        .unwrap();
    assert!(signal.success());
    let result = child.wait_with_output().unwrap();
    assert_eq!(result.status.code(), Some(143));
    let error: Value = serde_json::from_slice(&result.stdout).unwrap();
    assert_eq!(error["diagnostic"]["code"], "E_CANCELLED");
    assert!(
        error["retained_stage"]
            .as_str()
            .is_some_and(|path| Path::new(path).is_dir())
    );
    assert!(!output_path.exists());

    let deadline = Instant::now() + Duration::from_secs(5);
    loop {
        let status = Command::new("ps")
            .args(["-o", "stat=", "-p", &descendant.to_string()])
            .output()
            .unwrap();
        let state = String::from_utf8_lossy(&status.stdout).trim().to_owned();
        if state.is_empty() || state.starts_with('Z') {
            break;
        }
        assert!(
            Instant::now() < deadline,
            "renderer descendant {descendant} still running with state {state}"
        );
        thread::sleep(Duration::from_millis(50));
    }
}

#[cfg(unix)]
#[test]
fn interrupt_cancellation_kills_owned_group_and_returns_interrupt_status() {
    let (_fixture_guard, root) = fixture();
    let temp = tempfile::tempdir().unwrap();
    let child_pid_file = temp.path().join("descendant.pid");
    let executable = temp.path().join("pdflatex");
    let script = format!(
        "#!/bin/sh\nif [ \"$1\" = \"--version\" ]; then echo 'pdflatex fixture 1.0'; exit 0; fi\n(trap '' TERM; exec sleep 100) &\nchild=$!\necho $child > '{}'\ntrap 'exit 0' TERM\nwait $child\n",
        child_pid_file.display()
    );
    write_executable(&executable, &script);
    let output_path = temp.path().join("interrupted");
    let child = base_command(&root, &output_path, &executable)
        .stdout(Stdio::piped())
        .stderr(Stdio::piped())
        .spawn()
        .unwrap();
    let deadline = Instant::now() + Duration::from_secs(15);
    while !child_pid_file.exists() {
        assert!(
            Instant::now() < deadline,
            "renderer descendant did not start"
        );
        thread::sleep(Duration::from_millis(20));
    }
    let descendant: i32 = fs::read_to_string(child_pid_file)
        .unwrap()
        .trim()
        .parse()
        .unwrap();
    let signal = Command::new("kill")
        .args(["-INT", &child.id().to_string()])
        .status()
        .unwrap();
    assert!(signal.success());
    let result = child.wait_with_output().unwrap();
    assert_eq!(result.status.code(), Some(130));
    let error: Value = serde_json::from_slice(&result.stdout).unwrap();
    assert_eq!(error["diagnostic"]["code"], "E_CANCELLED");
    assert!(!output_path.exists());
    assert_process_stopped(descendant);
}

#[cfg(unix)]
#[test]
fn successful_renderer_passes_do_not_leave_owned_descendants() {
    let (_fixture_guard, root) = fixture();
    let temp = tempfile::tempdir().unwrap();
    let pid_dir = temp.path().join("pids");
    fs::create_dir(&pid_dir).unwrap();
    let executable = temp.path().join("pdflatex");
    let script = r##"#!/bin/sh
if [ "$1" = "--version" ]; then echo 'pdflatex fixture 1.0'; exit 0; fi
(trap '' TERM; exec sleep 100) &
child=$!
echo "$child" > "$RACE_DIR/$child"
printf 'nonempty fake PDF' > Archive.pdf
exit 0
"##;
    write_executable(&executable, script);
    let output_path = temp.path().join("success-with-child");
    let result = base_command(&root, &output_path, &executable)
        .env("RACE_DIR", &pid_dir)
        .output()
        .unwrap();
    assert!(
        result.status.success(),
        "{}",
        String::from_utf8_lossy(&result.stdout)
    );
    let pids: Vec<i32> = fs::read_dir(&pid_dir)
        .unwrap()
        .filter_map(Result::ok)
        .filter_map(|entry| entry.file_name().to_string_lossy().parse().ok())
        .collect();
    assert_eq!(pids.len(), 3, "one process-group descendant per pass");
    for pid in pids {
        assert_process_stopped(pid);
    }
}

#[cfg(unix)]
#[test]
fn nonzero_renderer_parent_cannot_leave_term_ignoring_descendant() {
    let (_fixture_guard, root) = fixture();
    let temp = tempfile::tempdir().unwrap();
    let pid_file = temp.path().join("descendant.pid");
    let executable = temp.path().join("pdflatex");
    let script = format!(
        "#!/bin/sh\nif [ \"$1\" = \"--version\" ]; then echo 'pdflatex fixture 1.0'; exit 0; fi\n(trap '' TERM; exec sleep 100) &\nchild=$!\necho $child > '{}'\nexit 17\n",
        pid_file.display()
    );
    write_executable(&executable, &script);
    let output_path = temp.path().join("failure-with-child");
    let result = base_command(&root, &output_path, &executable)
        .output()
        .unwrap();
    assert_eq!(
        result.status.code(),
        Some(1),
        "stderr={}",
        String::from_utf8_lossy(&result.stderr)
    );
    let error: Value = serde_json::from_slice(&result.stdout).unwrap();
    assert_eq!(error["diagnostic"]["code"], "E_RENDER");
    let pid: i32 = fs::read_to_string(pid_file)
        .unwrap()
        .trim()
        .parse()
        .unwrap();
    assert_process_stopped(pid);
    assert!(!output_path.exists());
}

#[cfg(unix)]
fn assert_process_stopped(pid: i32) {
    let deadline = Instant::now() + Duration::from_secs(5);
    loop {
        let status = Command::new("ps")
            .args(["-o", "stat=", "-p", &pid.to_string()])
            .output()
            .unwrap();
        let state = String::from_utf8_lossy(&status.stdout).trim().to_owned();
        if state.is_empty() || state.starts_with('Z') {
            break;
        }
        assert!(
            Instant::now() < deadline,
            "process {pid} remains active with state {state}"
        );
        thread::sleep(Duration::from_millis(50));
    }
}

#[test]
fn broken_pipe_does_not_change_success_or_failure_status() {
    let (_fixture_guard, root) = fixture();
    let output_parent = tempfile::tempdir().unwrap();
    let output_path = output_parent.path().join("success");
    let binary = env!("CARGO_BIN_EXE_problemarium");
    let mut child = Command::new(binary)
        .args(["--format=json", "build", "--source-root"])
        .arg(&root)
        .arg("--output")
        .arg(&output_path)
        .arg("--generate-only")
        .stdout(Stdio::piped())
        .stderr(Stdio::null())
        .spawn()
        .unwrap();
    drop(child.stdout.take());
    assert_eq!(child.wait().unwrap().code(), Some(0));
    assert!(output_path.join("build-record.json").is_file());

    let failed = Command::new(binary)
        .args(["--format=json", "build", "--source-root"])
        .arg(&root)
        .arg("--output")
        .arg(output_parent.path().join("failed"))
        .arg("--config")
        .arg(output_parent.path().join("missing.toml"))
        .stdout(Stdio::piped())
        .stderr(Stdio::null())
        .spawn()
        .unwrap();
    let mut failed = failed;
    drop(failed.stdout.take());
    assert_eq!(failed.wait().unwrap().code(), Some(1));

    let tools = tempfile::tempdir().unwrap();
    let pdflatex = readiness_executable(tools.path());
    let mut check = Command::new(binary);
    check
        .args(["--format=json", "check", "--source-root"])
        .arg(&root)
        .arg("--pdflatex")
        .arg(&pdflatex)
        .stdout(Stdio::piped())
        .stderr(Stdio::null());
    for key in [
        "PROBLEMARIUM_RENDER_PDFLATEX",
        "PROBLEMARIUM_RENDER_PASSES",
        "PROBLEMARIUM_LOGGING_LEVEL",
        "PROBLEMARIUM_LOGGING_COLOURED",
    ] {
        check.env_remove(key);
    }
    let mut check = check.spawn().unwrap();
    drop(check.stdout.take());
    assert_eq!(check.wait().unwrap().code(), Some(0));

    let mut check_failure = Command::new(binary);
    check_failure
        .args(["--format=json", "check", "--source-root"])
        .arg(&root)
        .arg("--config")
        .arg(output_parent.path().join("missing-check.toml"))
        .stdout(Stdio::piped())
        .stderr(Stdio::null());
    for key in [
        "PROBLEMARIUM_RENDER_PDFLATEX",
        "PROBLEMARIUM_RENDER_PASSES",
        "PROBLEMARIUM_LOGGING_LEVEL",
        "PROBLEMARIUM_LOGGING_COLOURED",
    ] {
        check_failure.env_remove(key);
    }
    let mut check_failure = check_failure.spawn().unwrap();
    drop(check_failure.stdout.take());
    assert_eq!(check_failure.wait().unwrap().code(), Some(1));
}

#[cfg(target_os = "linux")]
#[test]
fn non_broken_pipe_stdout_errors_keep_failure_status_and_report_published_output() {
    let (_fixture_guard, root) = fixture();
    let temp = tempfile::tempdir().unwrap();
    let output_path = temp.path().join("published");
    let result = Command::new(env!("CARGO_BIN_EXE_problemarium"))
        .args(["--format=json", "build", "--source-root"])
        .arg(&root)
        .arg("--output")
        .arg(&output_path)
        .arg("--generate-only")
        .stdout(Stdio::from(
            File::options().write(true).open("/dev/full").unwrap(),
        ))
        .stderr(Stdio::piped())
        .spawn()
        .unwrap()
        .wait_with_output()
        .unwrap();
    assert_eq!(result.status.code(), Some(1));
    assert!(output_path.join("build-record.json").is_file());
    let stderr = String::from_utf8_lossy(&result.stderr);
    assert!(stderr.contains("cannot write result to stdout"));
    assert!(stderr.contains(output_path.to_str().unwrap()));

    let failed = Command::new(env!("CARGO_BIN_EXE_problemarium"))
        .args(["--format=json", "build", "--source-root"])
        .arg(&root)
        .arg("--output")
        .arg(temp.path().join("failed"))
        .arg("--config")
        .arg(temp.path().join("missing.toml"))
        .stdout(Stdio::from(
            File::options().write(true).open("/dev/full").unwrap(),
        ))
        .stderr(Stdio::piped())
        .spawn()
        .unwrap()
        .wait_with_output()
        .unwrap();
    assert_eq!(failed.status.code(), Some(1));
    assert!(String::from_utf8_lossy(&failed.stderr).contains("cannot write failure result"));

    let tools = tempfile::tempdir().unwrap();
    let pdflatex = readiness_executable(tools.path());
    let check = Command::new(env!("CARGO_BIN_EXE_problemarium"))
        .args(["--format=json", "check", "--source-root"])
        .arg(&root)
        .arg("--pdflatex")
        .arg(&pdflatex)
        .stdout(Stdio::from(
            File::options().write(true).open("/dev/full").unwrap(),
        ))
        .stderr(Stdio::piped())
        .spawn()
        .unwrap()
        .wait_with_output()
        .unwrap();
    assert_eq!(check.status.code(), Some(1));
    let stderr = String::from_utf8_lossy(&check.stderr);
    assert!(stderr.contains("cannot write readiness result to stdout"));
    assert!(!stderr.contains("published output remains"));
}
