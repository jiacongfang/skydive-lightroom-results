#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export UV_INDEX_URL="${UV_INDEX_URL:-https://mirrors.aliyun.com/pypi/simple}"
exec uv run --with streamlit --with pillow --with numpy streamlit run compare_app.py --server.port "${PORT:-8501}" "$@"
