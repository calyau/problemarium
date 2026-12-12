use std::{fs::File, io, os::unix::process::CommandExt, process::Command};
#[allow(unsafe_code)]
#[allow(dead_code)]
pub(crate) fn bind_child_cwd(command: &mut Command, directory: File) {
    // SAFETY: captured owned directory remains live across fork; child executes
    // only async-signal-safe fchdir and allocation-free errno conversion.
    unsafe {
        command.pre_exec(move || rustix::process::fchdir(&directory).map_err(io::Error::from));
    }
}
