#!/bin/sh
# Run from the phone checkout. CORE is the Woltspace checkout to test against.
set -eu
: "${CORE:?set CORE to a core checkout}"
docker run --rm --user 65534:65534 -e HOME=/tmp -e UV_CACHE_DIR=/tmp/uv -e PYTHONDONTWRITEBYTECODE=1 \
  -e WOLTSPACE_CONNECTOR_LIB=/core/container/lib \
  -v "$CORE:/core:ro" -v "$PWD:/src:ro" -w /src --entrypoint sh ghcr.io/astral-sh/uv:python3.12-bookworm-slim \
  -c 'uv run -q --no-project --with pytest --with pywebpush python -m pytest -p no:cacheprovider -q tests/test_native_phone.py'
