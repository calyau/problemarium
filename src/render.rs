use crate::config::Config;
use crate::directory::Directory;
use crate::error::{ErrorCode, ProblemariumError, Stage, io_error};
use crate::output::Cancellation;
use crate::spawn::bind_child_cwd;
use rustix::process::{Pid, Signal, kill_process_group};
use std::fs;
use std::io::Read;
use std::path::{Path, PathBuf};
use std::process::{Command, Stdio};
use std::thread;
use std::time::{Duration, Instant};

#[cfg(unix)]
use std::os::unix::process::CommandExt;

pub(crate) fn render(
    config: &Config,
    book: &Directory,
    driver: &str,
    cancel: &Cancellation,
) -> Result<TeXInfo, ProblemariumError> {
    let executable = resolve_executable(&config.render().pdflatex)?;
    let version = executable_version(&executable, book, cancel)?;
    for pass in 1..=config.render().passes {
        if let Some(signal) = cancel.signal() {
            return Err(cancelled(signal));
        }
        let log_name = format!("pdflatex-pass-{pass}.log");
        let log = book.display_path().join(&log_name);
        let output = book
            .create_file_exclusive(std::ffi::OsStr::new(&log_name), 0o644)
            .map_err(|e| {
                io_error(
                    ErrorCode::Io,
                    Stage::Rendering,
                    "cannot create TeX pass log",
                    &log,
                    e,
                )
            })?;
        let stderr = output.try_clone().map_err(|e| {
            io_error(
                ErrorCode::Io,
                Stage::Rendering,
                "cannot duplicate TeX log handle",
                &log,
                e,
            )
        })?;
        let mut command = Command::new(&executable);
        command
            .arg("-no-shell-escape")
            .arg("-halt-on-error")
            .arg("-interaction=nonstopmode")
            .arg(driver)
            .stdin(Stdio::null())
            .stdout(Stdio::from(output))
            .stderr(Stdio::from(stderr));
        bind_child_cwd(&mut command, book.file()).map_err(|error| {
            io_error(
                ErrorCode::Io,
                Stage::Rendering,
                "cannot prepare renderer working directory",
                book.display_path(),
                error,
            )
        })?;
        #[cfg(unix)]
        command.process_group(0);
        let mut child = command.spawn().map_err(|e| {
            ProblemariumError::new(
                ErrorCode::Render,
                Stage::Rendering,
                format!("cannot start pdflatex pass {pass}: {e}"),
                Some(log.clone()),
            )
            .caused_by(e)
        })?;
        loop {
            if let Some(signal) = cancel.signal() {
                terminate_group(&mut child);
                return Err(cancelled(signal));
            }
            let status = match child.try_wait() {
                Ok(status) => status,
                Err(error) => {
                    terminate_group(&mut child);
                    return Err(ProblemariumError::new(
                        ErrorCode::Render,
                        Stage::Rendering,
                        format!("cannot inspect pdflatex pass {pass}: {error}"),
                        Some(log.clone()),
                    )
                    .caused_by(error));
                }
            };
            match status {
                Some(status) if status.success() => {
                    if !terminate_group(&mut child) {
                        return Err(ProblemariumError::new(
                            ErrorCode::Render,
                            Stage::Rendering,
                            format!(
                                "pdflatex pass {pass} exited successfully but its process group could not be stopped"
                            ),
                            Some(log.clone()),
                        ));
                    }
                    break;
                }
                Some(status) => {
                    terminate_group(&mut child);
                    return Err(ProblemariumError::new(
                        ErrorCode::Render,
                        Stage::Rendering,
                        format!(
                            "pdflatex pass {pass} failed with {status}; see retained log {}",
                            log.display()
                        ),
                        Some(log.clone()),
                    ));
                }
                None => thread::sleep(Duration::from_millis(25)),
            }
        }
    }
    if let Some(signal) = cancel.signal() {
        return Err(cancelled(signal));
    }
    check_final_references(book, config.render().passes)?;
    let executable = executable.to_str().ok_or_else(|| {
        ProblemariumError::new(
            ErrorCode::Encoding,
            Stage::Rendering,
            "resolved pdflatex path is not valid UTF-8",
            Some(executable.clone()),
        )
    })?;
    Ok(TeXInfo {
        executable: executable.to_owned(),
        version,
    })
}

#[derive(Debug, Clone, serde::Serialize)]
pub(crate) struct TeXInfo {
    pub executable: String,
    pub version: String,
}

fn executable_version(
    executable: &Path,
    book: &Directory,
    cancel: &Cancellation,
) -> Result<String, ProblemariumError> {
    if let Some(signal) = cancel.signal() {
        return Err(cancelled(signal));
    }
    let mut command = Command::new(executable);
    command
        .arg("--version")
        .stdin(Stdio::null())
        .stdout(Stdio::piped())
        .stderr(Stdio::piped());
    bind_child_cwd(&mut command, book.file()).map_err(|error| {
        io_error(
            ErrorCode::Io,
            Stage::Rendering,
            "cannot prepare renderer working directory",
            book.display_path(),
            error,
        )
    })?;
    #[cfg(unix)]
    command.process_group(0);
    let mut child = command.spawn().map_err(|error| {
        ProblemariumError::new(
            ErrorCode::Render,
            Stage::Rendering,
            format!("cannot query pdflatex version: {error}"),
            Some(executable.to_path_buf()),
        )
        .caused_by(error)
    })?;
    let status = loop {
        if let Some(signal) = cancel.signal() {
            let _ = terminate_group(&mut child);
            return Err(cancelled(signal));
        }
        match child.try_wait() {
            Ok(Some(status)) => break status,
            Ok(None) => thread::sleep(Duration::from_millis(25)),
            Err(error) => {
                let _ = terminate_group(&mut child);
                return Err(ProblemariumError::new(
                    ErrorCode::Render,
                    Stage::Rendering,
                    format!("cannot inspect pdflatex version process: {error}"),
                    Some(executable.to_path_buf()),
                )
                .caused_by(error));
            }
        }
    };
    if !terminate_group(&mut child) {
        return Err(ProblemariumError::new(
            ErrorCode::Render,
            Stage::Rendering,
            "pdflatex version process left an active child in its process group",
            Some(executable.to_path_buf()),
        ));
    }
    let mut output = String::new();
    if let Some(mut stdout) = child.stdout.take() {
        stdout.read_to_string(&mut output).map_err(|error| {
            ProblemariumError::new(
                ErrorCode::Render,
                Stage::Rendering,
                format!("cannot read pdflatex version output: {error}"),
                Some(executable.to_path_buf()),
            )
            .caused_by(error)
        })?;
    }
    if let Some(mut stderr) = child.stderr.take() {
        let mut diagnostic = String::new();
        stderr.read_to_string(&mut diagnostic).map_err(|error| {
            ProblemariumError::new(
                ErrorCode::Render,
                Stage::Rendering,
                format!("cannot read pdflatex version diagnostics: {error}"),
                Some(executable.to_path_buf()),
            )
            .caused_by(error)
        })?;
        output.push_str(&diagnostic);
    }
    if !status.success() {
        return Err(ProblemariumError::new(
            ErrorCode::Render,
            Stage::Rendering,
            format!("pdflatex --version failed with {status}: {}", output.trim()),
            Some(executable.to_path_buf()),
        ));
    }
    output
        .lines()
        .find(|line| !line.trim().is_empty())
        .map(str::trim)
        .map(str::to_owned)
        .ok_or_else(|| {
            ProblemariumError::new(
                ErrorCode::Render,
                Stage::Rendering,
                "pdflatex --version returned no version text",
                Some(executable.to_path_buf()),
            )
        })
}

pub(crate) fn resolve_executable(name: &str) -> Result<PathBuf, ProblemariumError> {
    let requested = Path::new(name);
    if requested.components().count() > 1 || requested.is_absolute() {
        let path = if requested.is_absolute() {
            requested.to_path_buf()
        } else {
            std::env::current_dir()
                .map_err(|e| {
                    ProblemariumError::new(
                        ErrorCode::Io,
                        Stage::Rendering,
                        "cannot resolve working directory for pdflatex",
                        None,
                    )
                    .caused_by(e)
                })?
                .join(requested)
        };
        return validate_executable(path);
    }
    let path_value = std::env::var_os("PATH").unwrap_or_default();
    for directory in std::env::split_paths(&path_value) {
        let candidate = directory.join(name);
        if candidate.is_file() {
            return validate_executable(candidate);
        }
    }
    #[cfg(target_os = "macos")]
    {
        let candidate = Path::new("/Library/TeX/texbin").join(name);
        if candidate.is_file() {
            return validate_executable(candidate);
        }
    }
    Err(ProblemariumError::new(
        ErrorCode::Render,
        Stage::Rendering,
        format!("cannot find pdflatex executable '{name}' on PATH"),
        None,
    ))
}

pub(crate) fn readiness_query(
    executable: &Path,
    arguments: &[&str],
    working_directory: &Directory,
    label: &str,
    cancel: &Cancellation,
) -> Result<String, ProblemariumError> {
    if let Some(signal) = cancel.signal() {
        return Err(cancelled(signal));
    }
    let mut command = Command::new(executable);
    command
        .args(arguments)
        .stdin(Stdio::null())
        .stdout(Stdio::piped())
        .stderr(Stdio::piped());
    bind_child_cwd(&mut command, working_directory.file()).map_err(|error| {
        io_error(
            ErrorCode::Io,
            Stage::Rendering,
            "cannot prepare readiness-query working directory",
            working_directory.display_path(),
            error,
        )
    })?;
    #[cfg(unix)]
    command.process_group(0);
    let mut child = command.spawn().map_err(|error| {
        ProblemariumError::new(
            ErrorCode::Render,
            Stage::Rendering,
            format!("cannot start {label}: {error}"),
            Some(executable.to_path_buf()),
        )
        .caused_by(error)
    })?;
    let mut stdout = child.stdout.take().expect("piped stdout");
    let mut stderr = child.stderr.take().expect("piped stderr");
    let stdout_reader = thread::Builder::new()
        .name("problemarium-check-stdout".to_owned())
        .spawn(move || {
            let mut bytes = Vec::new();
            stdout.read_to_end(&mut bytes).map(|_| bytes)
        })
        .map_err(|error| {
            let _ = terminate_group(&mut child);
            query_io_error(label, executable, "start stdout reader", error)
        })?;
    let stderr_reader = match thread::Builder::new()
        .name("problemarium-check-stderr".to_owned())
        .spawn(move || {
            let mut bytes = Vec::new();
            stderr.read_to_end(&mut bytes).map(|_| bytes)
        }) {
        Ok(reader) => reader,
        Err(error) => {
            let _ = terminate_group(&mut child);
            let _ = stdout_reader.join();
            return Err(query_io_error(
                label,
                executable,
                "start stderr reader",
                error,
            ));
        }
    };
    let status = loop {
        if let Some(signal) = cancel.signal() {
            let stopped = terminate_group(&mut child);
            let _ = stdout_reader.join();
            let _ = stderr_reader.join();
            if !stopped {
                return Err(ProblemariumError::new(
                    ErrorCode::Render,
                    Stage::Rendering,
                    format!("could not stop {label} process group after cancellation"),
                    Some(executable.to_path_buf()),
                ));
            }
            return Err(cancelled(signal));
        }
        match child.try_wait() {
            Ok(Some(status)) => break status,
            Ok(None) => thread::sleep(Duration::from_millis(25)),
            Err(error) => {
                let stopped = terminate_group(&mut child);
                let _ = stdout_reader.join();
                let _ = stderr_reader.join();
                let mut failure = ProblemariumError::new(
                    ErrorCode::Render,
                    Stage::Rendering,
                    format!("cannot inspect {label} process: {error}"),
                    Some(executable.to_path_buf()),
                )
                .caused_by(error);
                if !stopped {
                    failure.message.push_str("; process-group cleanup failed");
                }
                return Err(failure);
            }
        }
    };
    let stopped = terminate_group(&mut child);
    let stdout = stdout_reader
        .join()
        .map_err(|_| query_error(label, executable, "stdout reader panicked"))?
        .map_err(|error| query_io_error(label, executable, "read stdout", error))?;
    let stderr = stderr_reader
        .join()
        .map_err(|_| query_error(label, executable, "stderr reader panicked"))?
        .map_err(|error| query_io_error(label, executable, "read stderr", error))?;
    let stdout = String::from_utf8(stdout).map_err(|error| {
        ProblemariumError::new(
            ErrorCode::Encoding,
            Stage::Rendering,
            format!("{label} returned non-UTF-8 stdout: {error}"),
            Some(executable.to_path_buf()),
        )
        .caused_by(error)
    })?;
    let stderr = String::from_utf8_lossy(&stderr);
    if !stopped {
        return Err(query_error(
            label,
            executable,
            "process group remained active after query exit",
        ));
    }
    if !status.success() {
        return Err(ProblemariumError::new(
            ErrorCode::Render,
            Stage::Rendering,
            format!("{label} failed with {status}: {}", stderr.trim()),
            Some(executable.to_path_buf()),
        ));
    }
    if stdout.trim().is_empty() {
        return Err(query_error(
            label,
            executable,
            "successful query returned empty stdout",
        ));
    }
    Ok(stdout.trim().to_owned())
}

fn query_error(label: &str, executable: &Path, detail: &str) -> ProblemariumError {
    ProblemariumError::new(
        ErrorCode::Render,
        Stage::Rendering,
        format!("{label}: {detail}"),
        Some(executable.to_path_buf()),
    )
}

fn query_io_error(
    label: &str,
    executable: &Path,
    detail: &str,
    error: std::io::Error,
) -> ProblemariumError {
    ProblemariumError::new(
        ErrorCode::Io,
        Stage::Rendering,
        format!("{label}: cannot {detail}: {error}"),
        Some(executable.to_path_buf()),
    )
    .caused_by(error)
}

pub(crate) fn validate_executable(path: PathBuf) -> Result<PathBuf, ProblemariumError> {
    let metadata = fs::metadata(&path).map_err(|e| {
        ProblemariumError::new(
            ErrorCode::Render,
            Stage::Rendering,
            format!("pdflatex executable is missing: {e}"),
            Some(path.clone()),
        )
        .caused_by(e)
    })?;
    if !metadata.is_file() {
        return Err(ProblemariumError::new(
            ErrorCode::Render,
            Stage::Rendering,
            "pdflatex executable is not a regular file",
            Some(path),
        ));
    }
    #[cfg(unix)]
    {
        use std::os::unix::fs::PermissionsExt;
        if metadata.permissions().mode() & 0o111 == 0 {
            return Err(ProblemariumError::new(
                ErrorCode::Render,
                Stage::Rendering,
                "pdflatex executable is not executable",
                Some(path),
            ));
        }
    }
    let parent = path.parent().unwrap_or_else(|| Path::new("."));
    let basename = path.file_name().ok_or_else(|| {
        ProblemariumError::new(
            ErrorCode::Render,
            Stage::Rendering,
            "pdflatex executable path has no basename",
            Some(path.clone()),
        )
    })?;
    let parent = fs::canonicalize(parent).map_err(|e| {
        ProblemariumError::new(
            ErrorCode::Render,
            Stage::Rendering,
            format!("cannot resolve pdflatex executable directory: {e}"),
            Some(path.clone()),
        )
        .caused_by(e)
    })?;
    Ok(parent.join(basename))
}

fn terminate_group(child: &mut std::process::Child) -> bool {
    #[cfg(unix)]
    {
        let pid = Pid::from_child(child);
        let mut cleanup_sent = true;
        if process_group_exists(pid) {
            let _ = kill_process_group(pid, Signal::TERM);
            let deadline = Instant::now() + Duration::from_secs(2);
            while Instant::now() < deadline && process_group_exists(pid) {
                let _ = child.try_wait();
                thread::sleep(Duration::from_millis(25));
            }
            if process_group_exists(pid) {
                cleanup_sent = match kill_process_group(pid, Signal::KILL) {
                    Ok(()) => true,
                    Err(error) if error == rustix::io::Errno::SRCH => true,
                    Err(_) => false,
                };
            }
        }
        let reaped = child.wait().is_ok();
        reaped && cleanup_sent
    }
    #[cfg(not(unix))]
    {
        child.wait().is_ok()
    }
}

#[cfg(unix)]
fn process_group_exists(pid: Pid) -> bool {
    match rustix::process::test_kill_process_group(pid) {
        Ok(()) => true,
        Err(error) if error == rustix::io::Errno::SRCH => false,
        Err(_) => true,
    }
}

fn check_final_references(book: &Directory, passes: usize) -> Result<(), ProblemariumError> {
    let log_name = format!("pdflatex-pass-{passes}.log");
    let log = book.display_path().join(&log_name);
    let text = book
        .read_file(Path::new(&log_name))
        .map_err(|e| {
            io_error(
                ErrorCode::Io,
                Stage::Rendering,
                "cannot read final TeX log",
                &log,
                e,
            )
        })
        .and_then(|bytes| {
            String::from_utf8(bytes).map_err(|error| {
                ProblemariumError::new(
                    ErrorCode::Encoding,
                    Stage::Rendering,
                    "final TeX log is not UTF-8",
                    Some(log.clone()),
                )
                .caused_by(error)
            })
        })?;
    let normalized = text.replace("\r\n", "\n").replace('\r', "\n");
    let mut findings = Vec::new();
    if normalized.contains("There were undefined references")
        || regex::Regex::new(r"LaTeX Warning:\s+Reference\b.*?\bundefined\b")
            .is_ok_and(|re| re.is_match(&normalized))
    {
        findings.push("undefined reference");
    }
    if normalized.contains("There were multiply-defined labels")
        || regex::Regex::new(r"LaTeX Warning:\s+Label\b.*?multiply defined")
            .is_ok_and(|re| re.is_match(&normalized))
    {
        findings.push("multiply defined label");
    }
    if normalized
        .to_ascii_lowercase()
        .contains("destination with the same identifier")
    {
        findings.push("duplicate PDF destination");
    }
    if findings.is_empty() {
        Ok(())
    } else {
        Err(ProblemariumError::new(
            ErrorCode::Render,
            Stage::Rendering,
            format!(
                "final TeX pass has {}; see retained log {}",
                findings.join(", "),
                log.display()
            ),
            Some(log),
        ))
    }
}

fn cancelled(signal: i32) -> ProblemariumError {
    ProblemariumError::new(
        ErrorCode::Cancelled,
        Stage::Rendering,
        format!("build cancelled by signal {signal}"),
        None,
    )
    .with_signal(signal)
}
