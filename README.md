# The Lodge

A chat app for a [Woltspace](https://github.com/jerpint/woltspace) lodge: one page, on a phone or a wide screen, where the lodge's owner talks to their wolts. It runs as a single lodge connector on the owner's own computer. Each chat is its own session.

This is a proof of concept.

## What is here

- `native/phone/`: the connector (`phone_connector.py`), the small app that fronts it (`app.py`), sign-in checks (`access_login.py`) and the service worker for notifications. See `native/phone/README.md` for how sessions, pages, reactions and Web Push work, and `native/phone/LOOK.md` for where the look lives.
- `native/install-phone`: installs the connector and the built page into a lodge's data folder.
- `web/`: the page's source (React, Vite, Tailwind).
- `dist/`: the built page, as the installer ships it.
- `tests/`: the connector's tests, and the container scripts that install it into a throwaway lodge.

## Install

From this checkout, with the lodge's Python launcher and `uv` on PATH:

    native/install-phone --wolts-dir /path/to/wolts --owner you@example.com --phone-url https://native-phone.example.com

Then start the lodge. The installer's options are described in `native/phone/README.md`.

That is the install for a phone: the page lives at its own HTTPS address, `native-phone.<your domain>`, behind a Cloudflare Access sign-in.

### On this computer only

No public address and no sign-in service:

    native/install-phone --wolts-dir /path/to/wolts --owner you@example.com --local

Start the lodge, then run the command the installer printed: it gives a one-time link to `http://127.0.0.1:<port>`. The page answers only a browser on the same computer, under that address. Nothing passed on by a proxy or a tunnel gets in, so it is not reachable from a phone.

## Build the page

    cd web
    npm ci
    npm run build

## Test

    cd web && node --test tests/*.test.mjs
    WOLTSPACE_CONNECTOR_LIB=/path/to/woltspace/container/lib \
      uv run --no-project --with pytest --with pywebpush python -m pytest -q tests/test_native_phone.py

Run the connector tests with a throwaway `HOME`, never against a real lodge. `tests/run-native-phone.sh` and `tests/run-phone-install.sh` do it in a container.

## License

MIT
