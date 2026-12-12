set -eu
git -c safe.directory=/original-git clone --shared --no-checkout /original-git /tmp/source
git -C /tmp/source checkout --detach f064d5608baa88d46067a04cf62c7623bdd4c98c
useradd --uid 1000 --user-group --home-dir /tmp/verifier-home --no-create-home verifier
mkdir /tmp/cargo /tmp/target /tmp/verifier-home /tmp/probes
ln -s /registry /tmp/cargo/registry
chown -R 1000:1000 /tmp/source /tmp/cargo /tmp/target /tmp/verifier-home /tmp/probes
cd /tmp/source
uname -a
rustc -vV
runuser -u verifier -- env CARGO_HOME=/tmp/cargo CARGO_TARGET_DIR=/tmp/target python3 /control/runner.py
cp /tmp/gates.json /evidence/gates.json
for phase in version pass; do
 if test -f /tmp/probes/$phase/result.json; then cp /tmp/probes/$phase/result.json /evidence/retarget-$phase.json; fi
done
