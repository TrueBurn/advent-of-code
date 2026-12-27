#!/bin/bash
# run.sh ROUNDS : builds the kernels, then times them with the languages taking turns (needs Docker)
export MSYS_NO_PATHCONV=1
here="$(cd "$(dirname "$0")/.." && (pwd -W 2>/dev/null || pwd))"
start() { docker run -d --rm --cpus 5 -v "$here:/src:ro" "$1" sleep 1200; }
b=$(start blood-aoc) r=$(start rust:1-slim) t=$(start node:24-slim) p=$(start python:3.14-slim) c=$(start mcr.microsoft.com/dotnet/sdk:11.0)
trap 'docker rm -f $b $r $t $p $c >/dev/null' EXIT
docker exec $b bash -c 'mkdir /tmp/p && cp -r /src/package.blood /src/benchmark /tmp/p && cd /tmp/p && blood build aoc.benchmark.main --release -o /tmp/bench' || exit 1
docker exec $r rustc --edition 2024 -C opt-level=3 -o /tmp/bench /src/benchmark/bench.rs || exit 1
docker exec $c dotnet build -c Release /src/benchmark/bench.cs >/dev/null || exit 1
for _ in $(seq 1 "${1:-5}"); do
  docker exec $b /tmp/bench | sed 's/^/blood /'
  docker exec $r /tmp/bench | sed 's/^/rust /'
  docker exec $c dotnet run --no-build -c Release /src/benchmark/bench.cs | sed 's/^/csharp /'
  docker exec $t node /src/benchmark/bench.ts | sed 's/^/typescript /'
  docker exec $p python /src/benchmark/bench.py | sed 's/^/python /'
done
