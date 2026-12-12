#![allow(clippy::unwrap_used)]

mod common;

use common::{fixture, write_executable};
use serde_json::Value;
use std::fs;
#[cfg(target_os = "linux")]
use std::fs::File;
use std::path::{Path, PathBuf};
use std::process::{Command, Stdio};
use std::thread;
use std::time::{Duration, Instant};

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
}
