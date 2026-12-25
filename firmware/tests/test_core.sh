#!/usr/bin/env sh
set -eu
cd "$(dirname "$0")/../.."
BIN="$(mktemp)"
trap 'rm -f "$BIN"' EXIT
"${CC:-cc}" -std=c11 -Wall -Wextra -Werror -pedantic -I firmware/main/core firmware/tests/supervisor_test.c firmware/main/core/supervisor.c firmware/main/core/flight_computer.c firmware/main/core/receiver_diag.c -o "$BIN"
"$BIN"
