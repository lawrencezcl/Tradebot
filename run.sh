#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export NO_PROXY="127.0.0.1,localhost"
export no_proxy="127.0.0.1,localhost"
exec .venv/bin/uvicorn tradebot.api.server:app --host 127.0.0.1 --port 8787
