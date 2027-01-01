#!/bin/sh
# GitCraft starts your program with this script. Change it if your entry point moves.
exec node "$(dirname "$0")/main.js" "$@"
