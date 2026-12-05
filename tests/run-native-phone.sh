#!/bin/sh
# Run from the phone checkout. CORE is the Woltspace checkout to test against.
set -eu
: "${CORE:?set CORE to a core checkout}"
docker run --rm --user 65534:65534 -e HOME=/tmp -e PYTHONDONTWRITEBYTECODE=1 \
  -e WOLTSPACE_CONNECTOR_LIB=/core/container/lib \
  -v "$CORE:/core:ro" -v "$PWD:/src:ro" -w /src --entrypoint sh softie-lodge:trial \
  -c 'uv run --no-project --with pytest --with pywebpush python -m pytest -p no:cacheprovider -q tests/test_native_phone.py'
