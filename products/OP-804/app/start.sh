#!/usr/bin/env sh
cd "$(dirname "$0")"
exec python3 server.py --host 127.0.0.1 --port "${PORT:-8083}" "$@"
