#!/bin/sh
# Compiles your program. run.sh and the tests call it.
cd "$(dirname "$0")" && go build -o .gitcraft/main .
