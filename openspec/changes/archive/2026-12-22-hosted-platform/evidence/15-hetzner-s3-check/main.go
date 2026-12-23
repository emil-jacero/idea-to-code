// Throwaway check: can Substrate v1.1.0's S3 client do its calls against an S3 endpoint?
package main

import (
	"bytes"
	"context"
	"crypto/rand"
	"crypto/sha256"
	"encoding/hex"
	"errors"
	"fmt"
	"io"
	"net/url"
	"os"
	"strings"
	"time"

	"github.com/aws/aws-sdk-go-v2/aws"
	"github.com/aws/aws-sdk-go-v2/config"
	"github.com/aws/aws-sdk-go-v2/feature/s3/manager"
	"github.com/aws/aws-sdk-go-v2/service/s3"
	"github.com/aws/aws-sdk-go-v2/service/s3/types"
)

const mib = 1 << 20

var failed bool

func report(name string, err error) bool {
	if err != nil {
		failed = true
		fmt.Printf("FAIL %s: %v\n", name, strings.ReplaceAll(err.Error(), "\n", " "))
		return false
	}
	fmt.Printf("PASS %s\n", name)
	return true
}

// Same construction as pkg/objectstorage/env.go at v1.1.0.
func newClient(ctx context.Context) (*s3.Client, error) {
	cfg, err := config.LoadDefaultConfig(ctx)
	if err != nil {
		return nil, fmt.Errorf("loading S3 config: %w", err)
	}
	return s3.NewFromConfig(cfg, func(o *s3.Options) {
		if os.Getenv("AWS_S3_USE_PATH_STYLE") == "true" {
			o.UsePathStyle = true
		}
	}), nil
}

func copySource(bucket, object string) string {
	u := url.URL{Path: bucket + "/" + object}
	return u.EscapedPath()
}

func sum(b []byte) string { h := sha256.Sum256(b); return hex.EncodeToString(h[:]) }

func main() {
	for _, v := range []string{"AWS_ACCESS_KEY_ID", "AWS_SECRET_ACCESS_KEY", "AWS_ENDPOINT_URL", "AWS_REGION", "S3_BUCKET"} {
		if os.Getenv(v) == "" {
			fmt.Fprintf(os.Stderr, "missing environment variable %s\n", v)
			os.Exit(2)
		}
	}
	ctx, cancel := context.WithTimeout(context.Background(), 4*time.Minute)
	defer cancel()
	bucket := os.Getenv("S3_BUCKET")
	style := "virtual-host"
	if os.Getenv("AWS_S3_USE_PATH_STYLE") == "true" {
		style = "path"
	}
	fmt.Printf("addressing=%s endpoint=%s region=%s\n", style, os.Getenv("AWS_ENDPOINT_URL"), os.Getenv("AWS_REGION"))

	client, err := newClient(ctx)
	if !report("client-build", err) {
		os.Exit(1)
	}

	// Probe with no request body: tells bad credentials or region apart from an upload problem.
	_, err = client.HeadBucket(ctx, &s3.HeadBucketInput{Bucket: &bucket})
	report("HeadBucket (no body: credentials and region)", err)
	_, err = client.ListObjectsV2(ctx, &s3.ListObjectsV2Input{Bucket: &bucket, MaxKeys: aws.Int32(1)})
	report("ListObjectsV2 (no body: credentials and region)", err)
	fmt.Printf("checksum settings: AWS_REQUEST_CHECKSUM_CALCULATION=%q AWS_RESPONSE_CHECKSUM_VALIDATION=%q\n", os.Getenv("AWS_REQUEST_CHECKSUM_CALCULATION"), os.Getenv("AWS_RESPONSE_CHECKSUM_VALIDATION"))

	rnd := make([]byte, 4)
	rand.Read(rnd)
	prefix := "proto-check-" + hex.EncodeToString(rnd) + "/"
	kOrig, kCopy, kMulti, kBig := prefix+"orig", prefix+"copy", prefix+"multi", prefix+"upload-multipart"
	var made []string
	var uploadIDs [][2]string // key, id
	defer func() {
		cctx, c := context.WithTimeout(context.Background(), time.Minute)
		defer c()
		for _, u := range uploadIDs {
			client.AbortMultipartUpload(cctx, &s3.AbortMultipartUploadInput{Bucket: &bucket, Key: aws.String(u[0]), UploadId: aws.String(u[1])})
		}
		var derr error
		for _, k := range made {
			if _, err := client.DeleteObject(cctx, &s3.DeleteObjectInput{Bucket: &bucket, Key: aws.String(k)}); err != nil {
				derr = errors.Join(derr, err)
			}
		}
		report("DeleteObject (all made)", derr)
		if failed {
			os.Exit(1)
		}
	}()

	data := make([]byte, 12*mib)
	rand.Read(data)
	want := sum(data)

	// PutObject through the upload manager, 32 MiB parts, concurrency 4, as pkg/objectstorage/s3.go does.
	up := manager.NewUploader(client, func(u *manager.Uploader) { u.PartSize = 32 * mib; u.Concurrency = 4 })
	_, err = up.Upload(ctx, &s3.PutObjectInput{Bucket: &bucket, Key: &kOrig, Body: io.MultiReader(bytes.NewReader(data))})
	if !report("PutObject 12 MiB (upload manager, single part)", err) {
		return
	}
	made = append(made, kOrig)

	head, err := client.HeadObject(ctx, &s3.HeadObjectInput{Bucket: &bucket, Key: &kOrig})
	if err == nil && aws.ToInt64(head.ContentLength) != int64(len(data)) {
		err = fmt.Errorf("size %d, want %d", aws.ToInt64(head.ContentLength), len(data))
	}
	report("HeadObject", err)

	_, err = client.CopyObject(ctx, &s3.CopyObjectInput{Bucket: &bucket, Key: &kCopy, CopySource: aws.String(copySource(bucket, kOrig))})
	if report("CopyObject", err) {
		made = append(made, kCopy)
	}

	// Multipart copy, 2 parts: 5 MiB + 7 MiB, as copyMultipart does (no checksum or metadata options).
	func() {
		created, err := client.CreateMultipartUpload(ctx, &s3.CreateMultipartUploadInput{Bucket: &bucket, Key: &kMulti})
		if !report("CreateMultipartUpload", err) {
			return
		}
		uploadIDs = append(uploadIDs, [2]string{kMulti, aws.ToString(created.UploadId)})
		var parts []types.CompletedPart
		ranges := [][2]int64{{0, 5*mib - 1}, {5 * mib, 12*mib - 1}}
		for i, r := range ranges {
			n := int32(i + 1)
			out, err := client.UploadPartCopy(ctx, &s3.UploadPartCopyInput{
				Bucket: &bucket, Key: &kMulti, UploadId: created.UploadId, PartNumber: aws.Int32(n),
				CopySource:      aws.String(copySource(bucket, kOrig)),
				CopySourceRange: aws.String(fmt.Sprintf("bytes=%d-%d", r[0], r[1])),
			})
			if !report(fmt.Sprintf("UploadPartCopy part %d (range)", n), err) {
				return
			}
			parts = append(parts, types.CompletedPart{ETag: out.CopyPartResult.ETag, PartNumber: aws.Int32(n)})
		}
		_, err = client.CompleteMultipartUpload(ctx, &s3.CompleteMultipartUploadInput{
			Bucket: &bucket, Key: &kMulti, UploadId: created.UploadId,
			MultipartUpload: &types.CompletedMultipartUpload{Parts: parts},
		})
		if report("CompleteMultipartUpload", err) {
			made = append(made, kMulti)
			uploadIDs = nil
		}
	}()

	// Extra: the upload manager's real multipart path (40 MiB body, 32 MiB parts = 2 parts).
	big := make([]byte, 40*mib)
	rand.Read(big)
	_, err = up.Upload(ctx, &s3.PutObjectInput{Bucket: &bucket, Key: &kBig, Body: io.MultiReader(bytes.NewReader(big))})
	if report("PutObject 40 MiB (upload manager, multipart upload)", err) {
		made = append(made, kBig)
	}

	// GetObject of each key, whole body, sha256 against the original.
	for _, k := range []struct{ name, key string }{{"orig", kOrig}, {"copy", kCopy}, {"multi", kMulti}} {
		out, err := client.GetObject(ctx, &s3.GetObjectInput{Bucket: &bucket, Key: aws.String(k.key)})
		if err == nil {
			var body []byte
			body, err = io.ReadAll(out.Body)
			out.Body.Close()
			if err == nil && sum(body) != want {
				err = errors.New("sha256 differs from original")
			}
		}
		report("GetObject "+k.name+" sha256", err)
	}
	// Ranged GetObject as s3ranged.go does: first chunk with Range, total from Content-Range.
	out, err := client.GetObject(ctx, &s3.GetObjectInput{Bucket: &bucket, Key: &kOrig, Range: aws.String("bytes=0-4194303")})
	if err == nil {
		var body []byte
		body, err = io.ReadAll(out.Body)
		out.Body.Close()
		if err == nil && (sum(body) != sum(data[:4*mib]) || !strings.HasSuffix(aws.ToString(out.ContentRange), "/"+fmt.Sprint(len(data)))) {
			err = fmt.Errorf("range body or Content-Range wrong (%s)", aws.ToString(out.ContentRange))
		}
	}
	report("GetObject ranged (bytes=0-4194303, Content-Range)", err)

	pages := s3.NewListObjectsV2Paginator(client, &s3.ListObjectsV2Input{Bucket: &bucket, Prefix: &prefix})
	n := 0
	var lerr error
	for pages.HasMorePages() {
		p, e := pages.NextPage(ctx)
		if e != nil {
			lerr = e
			break
		}
		n += len(p.Contents)
	}
	if lerr == nil && n != len(made) {
		lerr = fmt.Errorf("listed %d objects, expected %d", n, len(made))
	}
	report("ListObjectsV2", lerr)
}
