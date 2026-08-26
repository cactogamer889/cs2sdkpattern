# Build stage: compile the viewer (template is embedded via include_str!)
FROM rust:1-slim AS build
WORKDIR /app
RUN apt-get update && apt-get install -y pkg-config libssl-dev && rm -rf /var/lib/apt/lists/*
COPY Cargo.toml Cargo.lock ./
COPY src ./src
RUN cargo build --release --bin cs2-sdk-viewer

# Runtime: data is mounted at /data (the dump output, e.g. include/)
FROM debian:bookworm-slim
WORKDIR /app
RUN apt-get update && apt-get install -y ca-certificates && rm -rf /var/lib/apt/lists/*
COPY --from=build /app/target/release/cs2-sdk-viewer /usr/local/bin/cs2-sdk-viewer
RUN useradd -m viewer
USER viewer
EXPOSE 8080
VOLUME ["/data", "/comparison"]
ENTRYPOINT ["cs2-sdk-viewer", "--headless", "--port", "8080", "--data", "/data", "--comparison", "/comparison/comparison.json"]
