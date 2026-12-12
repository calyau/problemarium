#![deny(unsafe_code)]

use std::fs::File;
use std::io;
use std::process::Command;

/// Register a child-only directory change using an owned descriptor.
pub(crate) fn bind_child_cwd(command: &mut Command, directory: &File) -> io::Result<()> {
    let directory = duplicate_directory(directory)?;
    // SAFETY: the callback owns `directory` until exec and invokes only rustix
    // fchdir plus allocation-free conversion of its raw OS error. It performs
    // no allocation, formatting, logging, environment access, locking, or
    // parent-process cwd mutation.
    #[allow(unsafe_code)]
    unsafe {
        use std::os::unix::process::CommandExt;

        command.pre_exec(move || {
            rustix::process::fchdir(&directory)
                .map_err(|error| io::Error::from_raw_os_error(error.raw_os_error()))
        });
    }
    Ok(())
}

fn duplicate_directory(directory: &File) -> io::Result<File> {
    let fd = rustix::io::fcntl_dupfd_cloexec(directory, 3).map_err(io::Error::from)?;
    Ok(File::from(fd))
}

#[cfg(test)]
mod tests {
    #![forbid(unsafe_code)]
    #![allow(clippy::unwrap_used)]

    use super::duplicate_directory;
    use std::fs::File;
    use std::os::fd::AsRawFd;
    use std::os::unix::fs::MetadataExt;

    #[test]
    fn child_directory_descriptor_is_owned_and_above_standard_streams() {
        let current = File::open(".").expect("open current directory");
        let duplicate = duplicate_directory(&current).expect("duplicate directory fd");
        assert!(duplicate.as_raw_fd() >= 3);
        let original = current.metadata().unwrap();
        let copied = duplicate.metadata().unwrap();
        assert_eq!(copied.dev(), original.dev());
        assert_eq!(copied.ino(), original.ino());
        assert!(
            rustix::io::fcntl_getfd(&duplicate)
                .unwrap()
                .contains(rustix::io::FdFlags::CLOEXEC)
        );
    }
}
