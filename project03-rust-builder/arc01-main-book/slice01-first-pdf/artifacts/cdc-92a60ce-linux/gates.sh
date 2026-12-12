set -eu
git -c safe.directory=/original-git clone --shared --no-checkout /original-git /tmp/source
git -C /tmp/source checkout --detach 92a60ce0e56bc2dc83810d77f718728c93311602
mkdir /tmp/cargo /tmp/target /tmp/verifier-home
ln -s /registry /tmp/cargo/registry
chown -R 1000:1000 /tmp/source /tmp/cargo /tmp/target /tmp/verifier-home
cd /tmp/source
uname -a
rustc -vV
for gate in fmt clippy tests docs; do
 case "$gate" in
 fmt) setpriv --reuid=1000 --regid=1000 --clear-groups env HOME=/tmp/verifier-home CARGO_HOME=/tmp/cargo CARGO_TARGET_DIR=/tmp/target cargo fmt --all -- --check ;;
 clippy) setpriv --reuid=1000 --regid=1000 --clear-groups env HOME=/tmp/verifier-home CARGO_HOME=/tmp/cargo CARGO_TARGET_DIR=/tmp/target cargo clippy --locked --offline --all-targets -- -D warnings ;;
 tests) setpriv --reuid=1000 --regid=1000 --clear-groups env HOME=/tmp/verifier-home CARGO_HOME=/tmp/cargo CARGO_TARGET_DIR=/tmp/target cargo test --locked --offline ;;
 docs) setpriv --reuid=1000 --regid=1000 --clear-groups env HOME=/tmp/verifier-home CARGO_HOME=/tmp/cargo CARGO_TARGET_DIR=/tmp/target RUSTDOCFLAGS=-Dwarnings cargo doc --locked --offline --no-deps ;;
 esac
done
