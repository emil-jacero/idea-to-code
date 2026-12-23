FROM golang:1.24 AS build
WORKDIR /src
COPY go.mod go.sum ./
RUN go mod download
COPY main.go ./
RUN CGO_ENABLED=0 go build -trimpath -o /out/proto-hetzner-s3 .

FROM gcr.io/distroless/static-debian12
COPY --from=build /out/proto-hetzner-s3 /proto-hetzner-s3
ENTRYPOINT ["/proto-hetzner-s3"]
