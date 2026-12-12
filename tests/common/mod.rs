#![allow(dead_code)]

use assert_cmd::Command;
use sha2::{Digest, Sha256};
use std::fs;
use std::io::Write;
use std::path::{Path, PathBuf};
use std::process::Stdio;
use tempfile::TempDir;

pub const PIN: &str = "408492de7f60b028e7458277dab1f5f833931f45";
pub const PROBLEM_REL: &str = "Problems/10-Differential-Equations/001-diff-eq-1/diff-eq-1.tex";
pub const SCRIPT_REL: &str = "Problems/10-Differential-Equations/001-diff-eq-1/diffplot1sol.m";

pub fn fixture() -> (TempDir, PathBuf) {
    let root = PathBuf::from(env!("CARGO_MANIFEST_DIR"));
    let witness = std::process::Command::new("git")
        .current_dir(&root)
        .args(["cat-file", "-e", &format!("{PIN}^{{commit}}")])
        .status()
        .expect("git is available for pinned fixtures");
    assert!(
        witness.success(),
        "the committed 408492d fixture witness is available"
    );

    for (path, expected) in [
        (
            PROBLEM_REL,
            "9af8e8ea887e66133eb714aef092d945a5513f8bc17b93b56aec8fb87dfd0113",
        ),
        (
            SCRIPT_REL,
            "ae7487c83371ec26adf6616cb334c0cd1721d4fcb56885664ec43974ae010ada",
        ),
    ] {
        let output = std::process::Command::new("git")
            .current_dir(&root)
            .args(["show", &format!("{PIN}:{path}")])
            .output()
            .expect("read pinned fixture bytes");
        assert!(output.status.success());
        assert_eq!(format!("{:x}", Sha256::digest(output.stdout)), expected);
    }

    let temp = tempfile::tempdir().expect("create disposable fixture root");
    let archive = std::process::Command::new("git")
        .current_dir(&root)
        .args([
            "archive",
            "--format=tar",
            PIN,
            "--",
            "Problems/01-1st-Order-Systems/001-First-Order",
            "Problems/10-Differential-Equations/001-diff-eq-1",
            "books/main/ArchiveHeader.tex",
            "books/main/nosolution.tex",
        ])
        .output()
        .expect("create fixture archive from the selected pin");
    assert!(
        archive.status.success(),
        "git archive: {}",
        String::from_utf8_lossy(&archive.stderr)
    );
    let mut tar = std::process::Command::new("tar")
        .args(["-x", "-C"])
        .arg(temp.path())
        .stdin(Stdio::piped())
        .spawn()
        .expect("tar is available to extract the committed fixture");
    tar.stdin
        .take()
        .expect("tar stdin")
        .write_all(&archive.stdout)
        .expect("write fixture archive");
    assert!(tar.wait().expect("wait for tar").success());
    let path = temp.path().to_path_buf();
    (temp, path)
}

pub fn cli() -> Command {
    let mut command = Command::cargo_bin("problemarium")
        .expect("problemarium binary is built for integration tests");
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

pub fn current_header(root: &Path) -> PathBuf {
    root.join("books/main/ArchiveHeader.tex")
}

pub fn earlier_template_layout(root: &Path) {
    let old = root.join("archive");
    fs::create_dir_all(&old).expect("create prior template layout");
    fs::copy(current_header(root), old.join("ArchiveHeader.tex")).expect("copy header");
    fs::copy(
        root.join("books/main/nosolution.tex"),
        old.join("nosolution.tex"),
    )
    .expect("copy placeholder");
    fs::remove_dir_all(root.join("books")).expect("remove current template layout");
}

pub fn write_executable(path: &Path, script: &str) {
    fs::write(path, script).expect("write test executable");
    #[cfg(unix)]
    {
        use std::os::unix::fs::PermissionsExt;
        fs::set_permissions(path, fs::Permissions::from_mode(0o755))
            .expect("make test executable executable");
    }
}

pub fn write_config(path: &Path, text: &str) {
    fs::write(path, text).expect("write test config");
}
