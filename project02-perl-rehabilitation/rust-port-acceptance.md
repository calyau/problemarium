# Rust port acceptance test for concurrent build publication

Duncan deferred this behavior to the 2.0.x Rust port. Carry this test into
the Rust build acceptance suite.

**Perl reproduction.** At `b6ee9d2`, the main builder checked that the
destination was absent at startup and later published with a plain directory
rename. A fixture renderer created an empty destination between those steps.
The builder returned success and replaced the directory, confirmed by a changed
inode. Publication must atomically fail if the destination exists at that
moment.

## Destination appears while a build is running

1. Start a build with a destination that does not exist. Use a fixture renderer
   and a synchronization barrier so the build has passed its initial destination
   check but cannot publish yet.
2. As a separate writer, create an **empty** directory at the exact destination.
   Record its filesystem identity. Release the build and let rendering and
   validation finish successfully.
3. Require a nonzero exit and a machine-readable destination-conflict diagnostic.
   Verify the competing directory retains its original identity and is still
   empty. No PDF, inventory, or attachment may appear inside it. Repeat with a
   sentinel file and verify its bytes also survive.
4. Run a positive control without the competing writer. Require success and a
   complete output at the requested destination.

Also run two valid builds against the same initially absent destination.
Synchronize them before publication and require exactly one success. The
losing build reports the destination conflict, and the published driver, PDF,
inventory, and attachments all belong to the winner. Give each fixture distinct
content so a mixed output would be detectable. Exercise the collision cases on
each supported filesystem/platform and use barriers instead of timed sleeps.
