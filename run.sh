#!/bin/sh
# GitCraft starts your program with this script. Change it if your entry point moves.
set -e
folder=$(cd "$(dirname "$0")" && pwd)
sh "$folder/build.sh"
exec "$folder/.gitcraft/main" "$@"
