use std::{fs, io, os::unix::process::CommandExt, process::{Command, Stdio}, thread, time::Duration};
fn bind_child_cwd(command: &mut Command, directory: fs::File) {
    // SAFETY: owned directory is captured and remains live across fork. The
    // child closure performs only fchdir and errno-to-io::Error conversion,
    // neither allocation, locks, environment access nor formatting. It changes
    // only the forked child's cwd; no Rust library state is modified.
    unsafe {
        command.pre_exec(move || rustix::process::fchdir(&directory).map_err(io::Error::from));
    }
}
fn held_path(directory: &fs::File) -> io::Result<std::path::PathBuf> {
    #[cfg(target_os = "macos")]
    {
        use std::os::unix::ffi::OsStringExt;
        let bytes = rustix::fs::getpath(directory)?.into_bytes();
        Ok(std::ffi::OsString::from_vec(bytes).into())
    }
    #[cfg(target_os = "linux")]
    {
        use std::os::fd::AsRawFd;
        fs::read_link(format!("/proc/self/fd/{}", directory.as_raw_fd()))
    }
}
fn check(value: bool) -> io::Result<()> {
    if value { Ok(()) } else { Err(io::Error::from(io::ErrorKind::Other)) }
}
fn main() -> io::Result<()> {
    let root = std::env::args_os().nth(1).ok_or_else(|| io::Error::from(io::ErrorKind::InvalidInput))?;
    let root = std::path::PathBuf::from(root);
    let original_cwd = std::env::current_dir()?;
    for retarget in [false, true] {
        let scope = root.join(if retarget { "retarget" } else { "normal" });
        let parent = scope.join("parent");
        let moved = scope.join("moved-parent");
        let replacement = scope.join("replacement");
        fs::create_dir_all(parent.join("stage/book"))?;
        fs::create_dir_all(replacement.join("stage/book"))?;
        let directory = fs::File::open(parent.join("stage/book"))?;
        let actual = if retarget {
            fs::rename(&parent, &moved)?;
            std::os::unix::fs::symlink(&replacement, &parent)?;
            moved.join("stage/book")
        } else { parent.join("stage/book") };
        let reported = held_path(&directory)?;
        use std::os::unix::fs::MetadataExt;
        let witness = fs::metadata(&reported)?;
        let held = directory.metadata()?;
        check(reported == actual.canonicalize()? && witness.dev() == held.dev() && witness.ino() == held.ino())?;
        println!("PASS: resolved held directory path and verified identity: {}", reported.display());
        let mut command = Command::new("/bin/sh");
        command.args(["-c", "pwd -P; printf stable > child-created"]);
        bind_child_cwd(&mut command, directory);
        let result = command.output()?;
        print!("{}", String::from_utf8_lossy(&result.stdout));
        check(result.status.success() && actual.join("child-created").is_file()
            && !replacement.join("stage/book/child-created").exists()
            && std::env::current_dir()? == original_cwd)?;
        println!("PASS: {} child uses held directory; replacement and caller cwd unchanged", if retarget { "retargeted" } else { "normal" });
        for signal in [rustix::process::Signal::INT, rustix::process::Signal::TERM] {
            let marker = format!("cancel-ready-{}", signal.as_raw());
            let script = format!("printf ready > {marker}; exec /bin/sleep 30");
            let mut command = Command::new("/bin/sh");
            command.args(["-c", &script]).stdin(Stdio::null()).stdout(Stdio::null()).stderr(Stdio::null()).process_group(0);
            bind_child_cwd(&mut command, fs::File::open(&actual)?);
            let mut child = command.spawn()?;
            let mut ready = false;
            for _ in 0..200 {
                if actual.join(&marker).is_file() { ready = true; break; }
                thread::sleep(Duration::from_millis(5));
            }
            if !ready { let _ = child.kill(); let _ = child.wait(); return Err(io::Error::from(io::ErrorKind::TimedOut)); }
            let pid = rustix::process::Pid::from_raw(child.id() as i32).ok_or_else(|| io::Error::from(io::ErrorKind::InvalidData))?;
            rustix::process::kill_process_group(pid, signal)?;
            let status = child.wait()?;
            check(!status.success() && std::env::current_dir()? == original_cwd
                && !replacement.join("stage/book").join(&marker).exists()
                && rustix::process::test_kill_process(pid).is_err())?;
            println!("PASS: signal {} on {} child terminates/reaps; caller cwd unchanged", signal.as_raw(), if retarget { "retargeted" } else { "normal" });
        }
    }
    Ok(())
}
