use rustix::fs::{AtFlags, Dir, FileType, Mode, OFlags, openat, statat};
use rustix::io::Errno;
use std::ffi::{OsStr, OsString};
use std::fs::File;
use std::io::{self, Read, Write};
use std::os::unix::ffi::OsStringExt;
use std::path::{Component, Path, PathBuf};
use std::sync::Arc;

/// An owned directory descriptor. Child operations never resolve through its display path.
#[derive(Debug, Clone)]
pub(crate) struct Directory {
    file: Arc<File>,
    display_path: PathBuf,
}

impl Directory {
    pub(crate) fn open_or_create_absolute(path: &Path) -> io::Result<Self> {
        if !path.is_absolute() {
            return Err(io::Error::new(
                io::ErrorKind::InvalidInput,
                "directory path must be absolute",
            ));
        }
        let mut current = Self::open_root()?;
        for component in path.components() {
            match component {
                Component::RootDir | Component::Prefix(_) => continue,
                Component::CurDir => continue,
                Component::ParentDir => {
                    return Err(io::Error::new(
                        io::ErrorKind::InvalidInput,
                        "directory path is not normalized",
                    ));
                }
                Component::Normal(name) => {
                    current = match current.open_dir(name) {
                        Ok(next) => next,
                        Err(error) if error.kind() == io::ErrorKind::NotFound => {
                            match rustix::fs::mkdirat(
                                &current.file,
                                name,
                                Mode::from_raw_mode(0o755u16 as _),
                            ) {
                                Ok(()) => {}
                                Err(error) if error == Errno::EXIST => {}
                                Err(error) => return Err(io::Error::from(error)),
                            }
                            current.open_dir(name)?
                        }
                        Err(error) => return Err(error),
                    };
                }
            }
        }
        Ok(current)
    }

    fn open_root() -> io::Result<Self> {
        let file = File::open("/")?;
        Ok(Self {
            file: Arc::new(file),
            display_path: PathBuf::from("/"),
        })
    }

    pub(crate) fn from_file(file: File, display_path: PathBuf) -> Self {
        Self {
            file: Arc::new(file),
            display_path,
        }
    }

    pub(crate) fn file(&self) -> &File {
        self.file.as_ref()
    }

    pub(crate) fn display_path(&self) -> &Path {
        &self.display_path
    }

    pub(crate) fn open_dir(&self, name: &OsStr) -> io::Result<Self> {
        validate_component(name)?;
        let fd = openat(
            self.file.as_ref(),
            name,
            OFlags::RDONLY | OFlags::DIRECTORY | OFlags::NOFOLLOW | OFlags::CLOEXEC,
            Mode::empty(),
        )
        .map_err(io::Error::from)?;
        Ok(Self {
            file: Arc::new(File::from(fd)),
            display_path: self.display_path.join(name),
        })
    }

    pub(crate) fn open_dir_all(&self, path: &Path, create: bool) -> io::Result<Self> {
        let mut current = self.clone();
        for name in normal_components(path)? {
            current = match current.open_dir(&name) {
                Ok(next) => next,
                Err(error) if create && error.kind() == io::ErrorKind::NotFound => {
                    match rustix::fs::mkdirat(
                        &current.file,
                        &name,
                        Mode::from_raw_mode(0o755u16 as _),
                    ) {
                        Ok(()) => {}
                        Err(error) if error == Errno::EXIST => {}
                        Err(error) => return Err(io::Error::from(error)),
                    }
                    current.open_dir(&name)?
                }
                Err(error) => return Err(error),
            };
        }
        Ok(current)
    }

    pub(crate) fn create_directory_all(&self, path: &Path) -> io::Result<Self> {
        self.open_dir_all(path, true)
    }

    pub(crate) fn open_file(&self, name: &OsStr) -> io::Result<File> {
        validate_component(name)?;
        let fd = openat(
            self.file.as_ref(),
            name,
            OFlags::RDONLY | OFlags::NOFOLLOW | OFlags::CLOEXEC,
            Mode::empty(),
        )
        .map_err(io::Error::from)?;
        Ok(File::from(fd))
    }

    pub(crate) fn create_file_exclusive(&self, name: &OsStr, mode: u16) -> io::Result<File> {
        validate_component(name)?;
        let fd = openat(
            self.file.as_ref(),
            name,
            OFlags::WRONLY | OFlags::CREATE | OFlags::EXCL | OFlags::NOFOLLOW | OFlags::CLOEXEC,
            Mode::from_raw_mode(mode as _),
        )
        .map_err(io::Error::from)?;
        Ok(File::from(fd))
    }

    pub(crate) fn create_file_all(&self, path: &Path, mode: u16) -> io::Result<File> {
        let (parent, name) = self.parent_and_name(path, true)?;
        parent.create_file_exclusive(&name, mode)
    }

    pub(crate) fn open_file_all(&self, path: &Path) -> io::Result<File> {
        let (parent, name) = self.parent_and_name(path, false)?;
        parent.open_file(&name)
    }

    fn parent_and_name(&self, path: &Path, create: bool) -> io::Result<(Self, OsString)> {
        let mut components = normal_components(path)?;
        let name = components.pop().ok_or_else(|| {
            io::Error::new(
                io::ErrorKind::InvalidInput,
                "file path must name a child entry",
            )
        })?;
        let parent_path = components.iter().collect::<PathBuf>();
        let parent = self.open_dir_all(&parent_path, create)?;
        Ok((parent, name))
    }

    pub(crate) fn read_file(&self, path: &Path) -> io::Result<Vec<u8>> {
        let mut file = self.open_file_all(path)?;
        let mut bytes = Vec::new();
        file.read_to_end(&mut bytes)?;
        Ok(bytes)
    }

    pub(crate) fn write_file_exclusive(
        &self,
        path: &Path,
        bytes: &[u8],
        mode: u16,
    ) -> io::Result<()> {
        let mut file = self.create_file_all(path, mode)?;
        file.write_all(bytes)
    }

    pub(crate) fn remove_file(&self, path: &Path) -> io::Result<()> {
        let (parent, name) = self.parent_and_name(path, false)?;
        rustix::fs::unlinkat(&parent.file, &name, rustix::fs::AtFlags::empty())
            .map_err(io::Error::from)
    }

    pub(crate) fn list_dir(&self, path: &Path) -> io::Result<Vec<OsString>> {
        let directory = self.open_dir_all(path, false)?;
        let mut entries = Dir::read_from(directory.file.as_ref()).map_err(io::Error::from)?;
        let mut names = Vec::new();
        while let Some(entry) = entries.read() {
            let entry = entry.map_err(io::Error::from)?;
            let name = OsString::from_vec(entry.file_name().to_bytes().to_vec());
            if name != OsStr::new(".") && name != OsStr::new("..") {
                names.push(name);
            }
        }
        Ok(names)
    }

    pub(crate) fn entry_type(&self, path: &Path) -> io::Result<FileType> {
        let stat = self.entry_stat(path)?;
        Ok(FileType::from_raw_mode(stat.st_mode as _))
    }

    pub(crate) fn names_same_directory(&self, name: &OsStr, child: &Directory) -> io::Result<bool> {
        validate_component(name)?;
        let entry = match statat(self.file.as_ref(), name, AtFlags::SYMLINK_NOFOLLOW) {
            Ok(entry) => entry,
            Err(error) if error == Errno::NOENT => return Ok(false),
            Err(error) => return Err(io::Error::from(error)),
        };
        if FileType::from_raw_mode(entry.st_mode as _) != FileType::Directory {
            return Ok(false);
        }
        let held = child.file.metadata()?;
        #[cfg(unix)]
        {
            use std::os::unix::fs::MetadataExt;
            Ok(entry.st_dev as u64 == held.dev() && entry.st_ino as u64 == held.ino())
        }
        #[cfg(not(unix))]
        {
            let _ = (entry, held);
            Ok(false)
        }
    }

    pub(crate) fn file_mode(&self, path: &Path) -> io::Result<u16> {
        let stat = self.entry_stat(path)?;
        #[cfg(target_os = "macos")]
        let raw_mode = u32::from(stat.st_mode);
        #[cfg(not(target_os = "macos"))]
        let raw_mode = stat.st_mode;
        Ok((raw_mode & 0o7777) as u16)
    }

    fn entry_stat(&self, path: &Path) -> io::Result<rustix::fs::Stat> {
        let (parent, name) = self.parent_and_name(path, false)?;
        statat(parent.file.as_ref(), name, AtFlags::SYMLINK_NOFOLLOW).map_err(io::Error::from)
    }

    pub(crate) fn metadata(&self) -> io::Result<std::fs::Metadata> {
        self.file.metadata()
    }

    pub(crate) fn same_directory(&self, other: &Directory) -> io::Result<bool> {
        let left = self.file.metadata()?;
        let right = other.file.metadata()?;
        #[cfg(unix)]
        {
            use std::os::unix::fs::MetadataExt;
            Ok(left.is_dir()
                && right.is_dir()
                && left.dev() == right.dev()
                && left.ino() == right.ino())
        }
        #[cfg(not(unix))]
        {
            Ok(left.is_dir() && right.is_dir() && left.file_type() == right.file_type())
        }
    }

    pub(crate) fn verified_path(&self) -> io::Result<PathBuf> {
        #[cfg(target_os = "macos")]
        let path = {
            let path = rustix::fs::getpath(self.file.as_ref()).map_err(io::Error::from)?;
            PathBuf::from(OsString::from_vec(path.to_bytes().to_vec()))
        };
        #[cfg(target_os = "linux")]
        let path = {
            use std::os::fd::AsRawFd;
            std::fs::read_link(format!("/proc/self/fd/{}", self.file.as_raw_fd()))?
        };
        let actual = std::fs::metadata(&path)?;
        let held = self.file.metadata()?;
        #[cfg(unix)]
        {
            use std::os::unix::fs::MetadataExt;
            if actual.dev() != held.dev() || actual.ino() != held.ino() {
                return Err(io::Error::from(Errno::NOENT));
            }
        }
        Ok(path)
    }
}

fn normal_components(path: &Path) -> io::Result<Vec<OsString>> {
    let mut result = Vec::new();
    for component in path.components() {
        match component {
            Component::Normal(name) => result.push(name.to_os_string()),
            Component::CurDir => {}
            _ => {
                return Err(io::Error::new(
                    io::ErrorKind::InvalidInput,
                    "path must contain only normal relative components",
                ));
            }
        }
    }
    Ok(result)
}

fn validate_component(name: &OsStr) -> io::Result<()> {
    use std::os::unix::ffi::OsStrExt;
    let bytes = name.as_bytes();
    if !bytes.is_empty()
        && bytes != b"."
        && bytes != b".."
        && !bytes.contains(&b'/')
        && !bytes.contains(&0)
    {
        Ok(())
    } else {
        Err(io::Error::new(
            io::ErrorKind::InvalidInput,
            "directory operation requires one normal component",
        ))
    }
}

#[cfg(test)]
mod tests {
    #![allow(clippy::unwrap_used)]

    use super::Directory;
    use std::ffi::OsStr;
    use std::path::Path;

    #[test]
    fn rejects_parent_and_absolute_relative_paths() {
        let temp = tempfile::tempdir().unwrap();
        let root =
            Directory::open_or_create_absolute(&temp.path().canonicalize().unwrap()).unwrap();
        assert!(root.open_dir_all(Path::new("../outside"), false).is_err());
        assert!(root.open_dir_all(Path::new("/outside"), false).is_err());
    }

    #[cfg(unix)]
    #[test]
    fn low_level_component_rejects_slash_dot_and_symlink_paths() {
        let temp = tempfile::tempdir().unwrap();
        let outside = tempfile::tempdir().unwrap();
        std::os::unix::fs::symlink(outside.path(), temp.path().join("link")).unwrap();
        let root =
            Directory::open_or_create_absolute(&temp.path().canonicalize().unwrap()).unwrap();
        assert!(root.open_dir(OsStr::new("link/.")).is_err());
        assert!(root.open_dir(OsStr::new("link")).is_err());
    }

    #[cfg(unix)]
    #[test]
    fn parent_entry_must_still_name_the_held_directory() {
        let temp = tempfile::tempdir().unwrap();
        let physical = temp.path().canonicalize().unwrap();
        let root = Directory::open_or_create_absolute(&physical).unwrap();
        let held = root.create_directory_all(Path::new("stage")).unwrap();
        std::fs::rename(physical.join("stage"), physical.join("moved")).unwrap();
        std::os::unix::fs::symlink(temp.path(), physical.join("stage")).unwrap();
        assert!(
            !root
                .names_same_directory(OsStr::new("stage"), &held)
                .unwrap()
        );
        assert!(
            root.names_same_directory(OsStr::new("moved"), &held)
                .unwrap()
        );

        std::fs::remove_file(physical.join("stage")).unwrap();
        std::fs::create_dir(physical.join("stage")).unwrap();
        assert!(
            !root
                .names_same_directory(OsStr::new("stage"), &held)
                .unwrap()
        );
    }
}
