# What replay.py runs in: `docker build -t trama-replay:1 tools/studies/rust`. Go is there for the tests of
# one project, whose programs are compiled to it; the rest are what native crates ask for.
FROM golang:1-bookworm AS go
FROM rust:1-bookworm
COPY --from=go /usr/local/go /usr/local/go
RUN apt-get update && apt-get install -y --no-install-recommends cmake clang protobuf-compiler && rm -rf /var/lib/apt/lists/*
ENV PATH="/usr/local/go/bin:${PATH}"
