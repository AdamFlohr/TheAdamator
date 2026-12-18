#!/usr/bin/env bash
set -eu
compiler="${CXX:-c++}"
if "$compiler" -fopenmp -O3 -ffast-math -march=native -std=c++17 mark.cpp -o film 2>build.log; then
  rm -f build.log
else
  echo "Using the single-threaded compiler path." >&2
  "$compiler" -std=c++17 -O3 -ffast-math -Wno-unknown-pragmas mark.cpp -o film
fi
