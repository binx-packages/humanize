#!/bin/sh
# Runs the package's tests with coverage: ./test.sh [binx test arguments]
#
# Every line must run (100%). The files in tests/data/ are what ICU, go-humanize and
# Carbon write (tools/compare/ made them): the tests compare humanize with them.
set -eu
cd "$(dirname "$0")"

binx test --coverage --min 100 "$@"
