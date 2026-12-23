#!/bin/sh
# Owner runs this. Needs: HETZNER_S3_ACCESS_KEY, HETZNER_S3_SECRET_KEY (secrets),
# S3_BUCKET, S3_ENDPOINT (plain), S3_REGION (optional, default: location part of the endpoint).
set -u
cd "$(dirname "$0")" || exit 2
missing=""
for v in HETZNER_S3_ACCESS_KEY HETZNER_S3_SECRET_KEY S3_BUCKET S3_ENDPOINT; do
  eval "val=\${$v:-}"
  [ -n "$val" ] || missing="$missing $v"
done
if [ -n "$missing" ]; then
  echo "run.sh: missing environment variable(s):$missing" >&2
  echo "example: S3_ENDPOINT=https://fsn1.your-objectstorage.com S3_BUCKET=my-bucket HETZNER_S3_ACCESS_KEY=... HETZNER_S3_SECRET_KEY=... ./run.sh" >&2
  exit 2
fi
if [ -z "${S3_REGION:-}" ]; then
  S3_REGION=$(printf '%s' "$S3_ENDPOINT" | sed -E 's#^[a-z]+://##; s#\..*$##')
fi
# Strip stray whitespace (a pasted newline breaks the signature), and report lengths only, never values.
trim() { printf '%s' "$1" | tr -d ' \t\r\n'; }
for v in HETZNER_S3_ACCESS_KEY HETZNER_S3_SECRET_KEY; do
  eval "raw=\${$v}"; clean=$(trim "$raw")
  echo "key check: $v has ${#raw} characters as saved, ${#clean} after removing whitespace" | tee -a outcome.pre
  eval "$v=\$clean"
done
# Pass the keys to the container by name only, so they never sit on a command line.
AWS_ACCESS_KEY_ID=$HETZNER_S3_ACCESS_KEY; AWS_SECRET_ACCESS_KEY=$HETZNER_S3_SECRET_KEY; export AWS_ACCESS_KEY_ID AWS_SECRET_ACCESS_KEY
engine=docker
command -v docker >/dev/null 2>&1 || engine=podman

$engine build -q -t proto-hetzner-s3 . >/dev/null || { echo "run.sh: image build failed" >&2; exit 2; }

out=outcome.txt
: > "$out"
[ -f outcome.pre ] && cat outcome.pre >> "$out" && rm outcome.pre
fail=0
run() { # $1 label, rest: extra -e args
  label=$1; shift
  echo "=== $label" | tee -a "$out"
  $engine run --rm \
    -e AWS_ACCESS_KEY_ID \
    -e AWS_SECRET_ACCESS_KEY \
    -e AWS_ENDPOINT_URL="$S3_ENDPOINT" \
    -e AWS_REGION="$S3_REGION" \
    -e S3_BUCKET="$S3_BUCKET" \
    ${RUN_EXTRA_ARGS:-} "$@" proto-hetzner-s3 2>&1 | tee -a "$out"
}
# POSIX sh has no PIPESTATUS: decide from the PASS/FAIL lines instead.
run "path-style (AWS_S3_USE_PATH_STYLE=true, as Substrate is configured)" -e AWS_S3_USE_PATH_STYLE=true
run "path-style with checksums only when required (AWS_REQUEST_CHECKSUM_CALCULATION=when_required)" -e AWS_S3_USE_PATH_STYLE=true -e AWS_REQUEST_CHECKSUM_CALCULATION=when_required -e AWS_RESPONSE_CHECKSUM_VALIDATION=when_required
run "virtual-host style (AWS_S3_USE_PATH_STYLE unset)"
# Decide before the summary: its own line starts with FAIL.
grep -q '^FAIL' "$out" && fail=1
{
  echo "=== summary"
  echo "date: $(date -u +%Y-%m-%dT%H:%M:%SZ)  endpoint: $S3_ENDPOINT  region: $S3_REGION"
  echo "FAIL lines: $(grep -c '^FAIL' "$out")  PASS lines: $(grep -c '^PASS' "$out")"
} | tee -a "$out"
# Leave no trace of the secrets in the file.
for s in "$HETZNER_S3_ACCESS_KEY" "$HETZNER_S3_SECRET_KEY"; do
  if grep -qF -- "$s" "$out"; then echo "run.sh: a secret appeared in $out; remove the file" >&2; rm "$out"; exit 3; fi
done
exit $fail
