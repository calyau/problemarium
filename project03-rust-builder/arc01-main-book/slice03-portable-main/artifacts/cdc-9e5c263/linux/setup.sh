set -eu
git -c safe.directory=/original-git clone --shared --no-checkout /original-git /tmp/source
git -C /tmp/source checkout --detach 9e5c26346af9ec19948403b9d37f0b3ef0e8ad8c
useradd --uid 1000 --user-group --home-dir /tmp/verifier-home --no-create-home verifier
mkdir /tmp/cargo /tmp/verifier-home /tmp/results
ln -s /registry /tmp/cargo/registry
chown -R 1000:1000 /tmp/source /tmp/cargo /tmp/verifier-home /tmp/results
cd /tmp/source
uname -a
rustc -vV
runuser -u verifier -- env CARGO_HOME=/tmp/cargo CARGO_TARGET_DIR=/tmp/source/target python3 /control/gates.py 9e5c26346af9ec19948403b9d37f0b3ef0e8ad8c /tmp/results
cp -a /tmp/results/. /evidence/
