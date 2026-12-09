# The Lodge

A chat app for a [Woltspace](https://github.com/jerpint/woltspace) lodge: one page, on a phone or a wide screen, where the lodge's owner talks to their wolts. It runs as a single lodge connector on the owner's own computer. Each chat is its own session.

This is a proof of concept.

## What is here

- `native/phone/`: the connector (`phone_connector.py`), the small app that fronts it (`app.py`), the check of the lodge's sign-in (`access_login.py`) and the service worker for notifications. See `native/phone/README.md` for how sessions, pages, reactions and Web Push work, and `native/phone/LOOK.md` for where the look lives.
- `native/install-phone`: installs the connector and the built page into a lodge's data folder.
- `web/`: the page's source (React, Vite, Tailwind).
- `dist/`: the built page, as the installer ships it.
- `tests/`: the connector's tests, and the container scripts that install it into a throwaway lodge.

## Install

From this checkout, with the lodge's Python launcher and `uv` on PATH:

    native/install-phone --wolts-dir /path/to/wolts

Then start the lodge. There is nothing to choose and nothing to type about addresses or sign-ins: the Lodge is a lodge app like any other.

- **A lodge with a named tunnel** serves it at `native-phone.<the lodge's domain>`, behind the same Cloudflare Access sign-in as the lodge's other apps. Whoever the owner lets in there is let in here. The Lodge finds out by itself which sign-in protects its address, and lets a request from outside in only when it carries a real one. An address with no sign-in in front of it stays closed to the outside.
- **A lodge without a tunnel** serves it on its own computer only, at `http://native-phone.localhost:7777`. A browser on that computer opens it with no key, like the lodge's own page. A change made on that computer must come from the page in a browser, which marks its requests as its own (`Sec-Fetch-Site: same-origin`); a request without that mark is refused. This keeps other pages and plain scripts from changing things in the owner's name; it is not a sign-in, since a program on that computer can still send the mark. Wolts act with their own lines through notify instead.

`--owner NAME` sets the name the owner's messages carry (default: the computer's user name). The other options are for tests and unusual setups; see `native/install-phone --help`.

## Build the page

    cd web
    npm ci
    npm run build

## Test

    cd web && node --test tests/*.test.mjs
    WOLTSPACE_CONNECTOR_LIB=/path/to/woltspace/container/lib \
      uv run --no-project --with pytest --with pywebpush python -m pytest -q tests/test_native_phone.py

Run the connector tests with a throwaway `HOME`, never against a real lodge. `tests/run-native-phone.sh` does it in a public uv container (`CORE` names a core checkout); `tests/run-phone-install.sh` installs into a lodge image you name with `IMAGE`.

## License

MIT
