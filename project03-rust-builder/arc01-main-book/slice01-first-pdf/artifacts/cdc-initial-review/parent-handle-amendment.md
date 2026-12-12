# Proposed bounded parent-handle correction

Status: **pending Operator decision; not issued to CC**. CDC design/review only.
Source checkpoint: 098ac71 on release/2.0.x. Slice 1 remains pinned to 408492d.
No production staging/spawn exception has been made. All slice rows remain open.

## Existing contract and actual failure

The approved slice-plan.md implementation recipe says: “Forbid unsafe code in
 the application/library and configure selected named lints.” Its snapshot
sequence also requires staging and publication to use the same opened parent
handle. Neither requirement can silently replace the other.

[parent-retarget-failure.json](parent-retarget-failure.json) preserves the actual
Rust CLI failure. At the configured renderer's version barrier, CDC moved the
validated parent and replaced its old pathname with a symlink to a disposable
source fixture containing a matching stage. The builder then created seven
files there, including build-record.json and TeX pass logs, before its final
parent identity check rejected publication. It also reported the stale stage
pathname through the replacement. No teaching source was changed. The fixture
renderer proves filesystem/cwd behavior, not real PDF correctness.

The initial CDC design did not resolve the child-directory API boundary closely
enough. Repeated pathname identity checks do not close this race.

## Precise proposed exception

Permit exactly one private Unix child-cwd adapter, src/spawn.rs, to register a
pre_exec closure with the shape below. No new dependency, helper executable,
public API or runtime requirement is proposed. Requested clap/confyg/twyg and
selected rustix remain unchanged. CC authors the actual implementation only
after the amendment is approved and a numbered correction is issued.

```rust
use std::{fs::File, io, os::unix::process::CommandExt, process::Command};

#[allow(unsafe_code)]
pub(crate) fn bind_child_cwd(command: &mut Command, directory: File) {
    // SAFETY: the closure owns the directory through fork and exec setup.
    // It performs only async-signal-safe fchdir and allocation-free errno
    // conversion; no allocation, formatting, locks, environment access, or
    // destructors run in the callback. Only the forked child's cwd changes.
    unsafe {
        command.pre_exec(move || {
            rustix::process::fchdir(&directory).map_err(io::Error::from)
        });
    }
}
```

All argument preparation, fd duplication, stdio setup, logging and error
formatting stay in the parent. Capture an owned File, never a bare fd whose
owner can close it. The child receives the inherited open fd before CLOEXEC
closes it at exec. The callback borrows that owner and never drops it. Failure
returns a raw OS error through Command::spawn; it never panics or allocates.
Use this adapter for every renderer child that needs a workspace cwd, including
version probing. Preserve process-group ownership and cleanup on every path.
Do not temporarily change the library caller's process cwd.

## Keep the lint boundary closed

Change the package default unsafe_code from forbid to deny solely because a
forbid cannot be overridden locally. Set forbid(unsafe_code) on every other
library module declaration, including their descendants, and on the binary,
build script and integration-test crate roots. Keep deny on the library root
and spawn module; allow only on the one private adapter function above. Add
unsafe_op_in_unsafe_fn and clippy::undocumented_unsafe_blocks as deny. No blanket
module allowance, extra unsafe function/block, raw-fd construction or FFI call
is authorized by this exception. CDC checks the exact unsafe/allow inventory
in the final diff. A later expansion requires a separate decision.

The isolated [lint proof](fd-cwd-probe/lint-proof.json) compiles this boundary,
then separately injects unsafe in an ordinary forbidden module and outside
the permitted adapter function. Both injections fail compilation as expected.
This proves the proposed lint arrangement, not the final product arrangement.

## Descriptor-relative filesystem correction remains mandatory

The adapter alone is insufficient. Open the first validated existing output
ancestor before creating missing components; use owned directory fds and safe
rustix mkdirat/openat calls, rejecting symlinks component by component. Create
the private sibling stage through the held final-parent fd. Keep owned stage
and book directory fds. All later builder writes, reads, hashes, enumeration,
copy destinations and renderer logs must use these anchors and relative
components, rather than reconstructing the mutable parent pathname. Snapshot
discovery must also consume the held snapshot, without reopening it through a
retargeted absolute path. Use no-follow/exclusive creation where appropriate;
never follow a staged symlink into source. The same original parent fd and
stage basename remain the inputs to rustix NOREPLACE publication. Final parent
identity mismatch still rejects publication; no plain-rename fallback.

Resolve retained-stage diagnostics from the held stage: safe rustix::fs::getpath
(F_GETPATH) on Mac; readlink of /proc/self/fd/<fd> on Linux. These run only in
the parent, where allocation is allowed. Verify the returned path's device and
inode against the held fd before reporting it, and resolve any log diagnostic
relative to that verified stage. A replacement path must never be presented as
retained evidence. If external deletion/unlinking prevents a verified reachable
path, report retained_stage=null and explicitly state that recovery failed,
including held object identity in diagnostic cause; do not invent a location.
No new JSON field is needed. In the tested parent-move case the path is
recoverable and must name the moved real stage.

## Source-checked safety reasoning and executable proof

The matching installed Rust is rustc 1.95.0 (59807616e 2026-04-14).
Its actual source os/unix/process.rs:62–114 documents pre_exec's post-fork,
async-signal-safe-only contract and fd duplication requirements; :241–246
boxes the closure during parent registration. Its io/error.rs:687–689 routes
from_raw_os_error into the inline OS-error representation; the selected
repr_bitpacked.rs:167 onward encodes the integer, without heap allocation.

Selected rustix 1.1.4 process/chdir.rs:39–41 borrows the fd. Its Mac libc
backend process/syscalls.rs:89 calls libc fchdir plus integer errno conversion;
its Linux raw backend :43 uses the fchdir syscall. io/errno.rs:58–62 converts
Errno through std::io::Error::from_raw_os_error. No callback operation opens a
path, mutates environment, obtains a lock or formats an error. fchdir is in
[POSIX's async-signal-safe set, documented by the Linux man-pages project](https://man7.org/linux/man-pages/man7/signal-safety.7.html).
The matching local std source is the primary pinned API witness, rather than
the newer online std documentation. Recheck this proof if toolchain/backend or
callback contents change. Rust safety guidance US-01–05,12–13,18,32 applies.

[Executable source, lockfile, hashes and commands](fd-cwd-probe/results.json)
and [Mac](fd-cwd-probe/mac.log)/[Linux](fd-cwd-probe/linux.log) transcripts show
8 passing assertions per platform: normal cwd; moved parent plus replacement
symlink; unchanged caller cwd/replacement tree; INT/TERM termination and direct
child reaping in both arrangements; held-path recovery verified by device/inode.
Linux uses container-owned /tmp with the exact approved gate image, network
blocked and a separate Linux target. The small proof is intentionally separate
from production and does not claim complete descendant cleanup, publication,
real rendering, or Slice 1 acceptance.

The safe API alternatives checked were std::Command path-only current_dir,
rustix's process-global fchdir, actual failing Mac /dev/fd directory paths,
cached nix 0.31.4/0.32.0 spawn actions (no fchdir), cap-std's filesystem surface,
and command-fds' fd mapping surface. No surveyed safe API supplied the required
child cwd. This is a bounded check, not a claim that no crate can ever do it.
A helper process could fchdir safely in its own process, but a reusable library
then needs a discoverable additional executable or self-exec protocol, fd
transfer, packaging/location rules and cancellation/status propagation. That
changes the one-package library/runtime contract substantially. A Perl/Python
helper would additionally undo the Rust runtime independence goal.

## Required production return before acceptance

After approval, issue numbered refinement 02 retaining every prior obligation.
CC must prove the exact original retarget witness now leaves replacement/source
unchanged while any writes remain in the held real stage, publication rejects,
and retained_stage/log evidence names that real stage. Add early missing-parent
creation and nested stage-component retarget guards, not only a final check.
Run on actual Mac and native Linux, with no test-only production hooks.

Also rerun real TeX/fresh Perl comparison; normal success; generate-only;
render failure/spawn failure; INT and TERM during version and rendering;
descendant cleanup on success/failure/cancellation; competing empty/sentinel
outputs; two distinct writers with one complete unmixed winner; source-change
and source census checks; current CLI/config/library obligations; locked Cargo,
strict Clippy, fmt, docs and CI wiring gates. Include caller cwd stability in
the library concurrency evidence. CDC independently reproduces substantive
cases at the final source commit. The isolated proof above replaces none of
those required production gates.
