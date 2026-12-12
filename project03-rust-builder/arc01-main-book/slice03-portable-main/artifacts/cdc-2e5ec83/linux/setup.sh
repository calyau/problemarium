set -eu
git -c safe.directory=/original-git clone --shared --no-checkout /original-git /tmp/code
git -C /tmp/code checkout --detach 2e5ec8302601301f284b063b1b8bdd6da52399bb
useradd --uid 1000 --user-group --home-dir /tmp/verifier-home --no-create-home verifier
mkdir /tmp/cargo /tmp/target /tmp/verifier-home /tmp/input /tmp/results
ln -s /registry /tmp/cargo/registry
git -C /tmp/code archive fc63ef9fc03a65a6cf740666341f5c5db5be926f | tar -x -C /tmp/input
chown -R 1000:1000 /tmp/code /tmp/cargo /tmp/target /tmp/verifier-home /tmp/input /tmp/results
cd /tmp/code
uname -a
rustc -vV
runuser -u verifier -- env CARGO_HOME=/tmp/cargo CARGO_TARGET_DIR=/tmp/target cargo build --locked --offline --release
runuser -u verifier -- python3 /control/runner.py /tmp/results /tmp/input /tmp/target/release/problemarium /usr/bin/pdflatex Linux-aarch64
cp -a /tmp/results/. /evidence/
