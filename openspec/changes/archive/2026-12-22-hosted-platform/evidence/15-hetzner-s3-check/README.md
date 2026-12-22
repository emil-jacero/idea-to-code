# Hetzner Object Storage as the snapshot store of agent-substrate v1.1.0

## Hypothesis

Hetzner Object Storage accepts every S3 call that the AWS SDK for Go v2 client of agent-substrate v1.1.0 makes for its snapshot store.

## Setup

Substrate files read at tag v1.1.0 (read-only, via `gh api`): `pkg/objectstorage/env.go`, `pkg/objectstorage/s3.go`, `pkg/objectstorage/s3ranged.go`, `internal/objectstore/s3.go`, `go.mod`.

Client: `config.LoadDefaultConfig(ctx)` then `s3.NewFromConfig` with `UsePathStyle = true` when `AWS_S3_USE_PATH_STYLE=true`. No custom checksum, metadata or content-type options anywhere.

SDK versions (same as Substrate's go.mod): aws-sdk-go-v2 v1.41.7, config v1.32.17, service/s3 v1.101.0, feature/s3/manager v1.22.10, smithy-go v1.25.1.

S3 calls Substrate makes:

| Where | Call | Options |
|---|---|---|
| pkg/objectstorage/s3.go PutObject | upload manager `Upload` (PutObject, or CreateMultipartUpload + UploadPart + CompleteMultipartUpload above the part size) | PartSize 32 MiB, concurrency 4, streamed body |
| pkg/objectstorage/s3ranged.go | GetObject with `Range` (first chunk, total size read from Content-Range), then ranged GetObject per chunk | none else |
| internal/objectstore/s3.go Copy | HeadObject, then CopyObject below 5 GiB | CopySource = URL-escaped `bucket/key` |
| internal/objectstore/s3.go copyMultipart (at or above 5 GiB) | CreateMultipartUpload, UploadPartCopy, CompleteMultipartUpload, AbortMultipartUpload on failure | 1 GiB parts, 4 at once, `CopySourceRange` `bytes=start-end` |
| internal/objectstore/s3.go List | ListObjectsV2 paginator | Prefix |
| internal/objectstore/s3.go Delete | DeleteObject (one at a time; NotFound treated as success) | none |

Program: `main.go` builds the client as env.go does and, under `proto-check-<random>/`, does: upload-manager Put of 12 MiB; HeadObject; CopyObject; multipart copy in 2 parts (5 MiB + 7 MiB, UploadPartCopy with ranges); an extra 40 MiB upload-manager Put (real multipart upload, 32 MiB parts); GetObject of orig, copy and multi with sha256 compare; a ranged GetObject with Content-Range; ListObjectsV2; DeleteObject of everything, with AbortMultipartUpload of leftovers. One PASS or FAIL line per call, exit 1 on any FAIL, keys never printed. `Dockerfile` makes a static image `proto-hetzner-s3`.

Owner prep: in the Hetzner Console create a bucket (Object Storage), create S3 credentials (access key and secret key), and note the endpoint of the bucket's location, for example `https://fsn1.your-objectstorage.com`.

## Run

```sh
export HETZNER_S3_ACCESS_KEY=...   # secret
export HETZNER_S3_SECRET_KEY=...   # secret
export S3_BUCKET=<bucket name>
export S3_ENDPOINT=https://fsn1.your-objectstorage.com
# optional: S3_REGION (default: location part of the endpoint, fsn1)
./run.sh
```

It runs twice (path-style, then virtual-host style), writes `outcome.txt` (no secrets) and exits non-zero on any FAIL. Path-style is how Substrate is configured; a virtual-host FAIL is informative only. The copy of 5 GiB and above is not run (too slow and costly); the multipart copy calls are the same calls on small parts.

## Outcome

Local, against a throwaway chainguard `minio` container (path style): all 15 lines PASS, exit 0, bucket empty afterwards. A missing bucket gives FAIL with the error text and non-zero exit. Without variables the program exits 2 naming the variable; `run.sh` exits 2 naming all missing variables. `run.sh` end to end against the stand-in worked; its virtual-host pass failed only because the stand-in has no wildcard DNS (expected, not a Hetzner signal). The image builds.

Not proven locally: S3-side behaviour of Hetzner itself (CopyObject, UploadPartCopy with ranges, minimum part sizes, SDK default checksums on Hetzner).

Owner runs against a Hetzner bucket in hel1 (endpoint `https://hel1.your-objectstorage.com`, region `hel1`):

- Runs 1 and 2: SignatureDoesNotMatch on every call; the secret key was wrong, and the owner made new keys.
- Run 3: the keys were valid (20 and 40 characters); PutObject gave 403 AccessDenied.
- Runs 4 and 5 (13:50 and 13:51 UTC, minutes after the new keys were made): every call Substrate needs passed in at least one pass, and the copies matched by sha256, but scattered calls of every kind got 403 AccessDenied or Forbidden, from nine different gateways.
- Run 6 (2026-12-21T16:16:24Z, about two and a half hours after the keys were made): 51 PASS and 0 FAIL, in all three passes (path style as Substrate is configured, path style with checksums only when required, and virtual-host style). CopyObject, the ranged multipart UploadPartCopy, CompleteMultipartUpload and the multipart upload all passed, and every copy matched by sha256. The SDK warned "Response has no supported checksum" on the GetObject calls with default checksum settings, which only means that the response was not validated. `outcome.txt` holds this run.

Run 6 exited 1 with no FAIL line: `run.sh` tested for a line starting with `FAIL` after it had written its summary line `FAIL lines: 0`. The test now runs before the summary.

Hypothesis held. Hetzner Object Storage answered every S3 call that Substrate v1.1.0 makes, with Substrate's SDK and path-style addressing, once the new keys had spread; the 403 answers of runs 4 and 5 came minutes after the keys were made and were gone in run 6.
