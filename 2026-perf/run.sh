#!/bin/bash
# run.sh LANGUAGE DAY : builds one fast version and solves day-DAY/input.txt with it (Linux)
set -e
cd "$(dirname "$0")/day-$2"
case $1 in
  rust) # static linking halves the time of an empty program
    rustc --edition 2024 -O -C target-feature=+crt-static -o solution solution.rs; ./solution ;;
  blood)
    (cd .. && blood build "aoc.day$2.main" --release -o "day-$2/solution" >/dev/null); ./solution ;;
  csharp) # a native program, compiled ahead of time; needs clang
    dotnet publish solution.cs -o out -p:OptimizationPreference=Speed -p:InvariantGlobalization=true \
      -p:StaticExecutable=true -p:PositionIndependentExecutable=false >/dev/null; ./out/solution ;;
  typescript) # CommonJS starts faster than an ES module, but has no import.meta
    tsc solution.ts --noCheck --ignoreConfig --target esnext --module commonjs --removeComments --outDir out
    sed 's/import\.meta\.main/true/' out/solution.js > solution.cjs; node solution.cjs ;;
  python) # -I -S skips site-packages at start-up
    python -c "import py_compile; py_compile.compile('solution.py', 'solution.pyc', doraise=True)"
    python -I -S solution.pyc ;;
  *) echo "usage: run.sh rust|blood|csharp|typescript|python DAY" >&2; exit 2 ;;
esac
