#!/bin/sh
# From the checkout root. No published ports, lodge data, or provider credentials.
# IMAGE is a Woltspace lodge image to install into (it has the node user, curl and uv).
set -eu
: "${IMAGE:?set IMAGE to a Woltspace lodge image}"
docker run --rm -i --add-host fixture.cloudflareaccess.com:127.0.0.1 --user node -e HOME=/tmp/test-home -e WOLTSPACE_WOLTS_DIR=/tmp/test-wolts \
  -e WOLTSPACE_ISOLATION=external -e WOLTSPACE_ENTRYPOINT=1 -e WOLTSPACE_PUBLIC_TUNNEL=false \
  -v "$PWD:/source:ro" -w /source --entrypoint sh "$IMAGE" -es <<'INNER'
mkdir -p "$HOME" "$WOLTSPACE_WOLTS_DIR/.space/platform"
cfg="$WOLTSPACE_WOLTS_DIR/.space/platform/config.json"
printf '%s\n' '{"test_setting":17}' > "$cfg"
legacy="$WOLTSPACE_WOLTS_DIR/apps/lodgephone"
mkdir -p "$legacy"
echo '{"name":"lodgephone","port":4391,"start":"python3 -m http.server $PORT --bind 127.0.0.1","keeper":"softie"}' > "$legacy/woltspace.json"
echo legacy > "$legacy/index.html"
echo private-history > "$legacy/history.db"
chmod 000 "$legacy/history.db"
# Serve the old fixture across first install, without needing a lodge restart.
python3 -m http.server 4391 --bind 127.0.0.1 --directory "$legacy" >/tmp/old.log 2>&1 &
oldpid=$!
uv run --no-project --with cryptography python tests/access_fixture.py >/tmp/issuer.log 2>&1 &
for i in $(seq 1 20); do test -s /tmp/owner.jwt && break; sleep 1; done
test -s /tmp/owner.jwt || { cat /tmp/issuer.log; exit 1; }

curl -fsS http://127.0.0.1:4391/ | grep -qx legacy
native/install-phone --wolts-dir "$WOLTSPACE_WOLTS_DIR" --owner test.owner@gmail.com --port 4398 --app-port 4399 --phone-url https://native-phone.localhost \
    --access-team fixture.cloudflareaccess.com --access-aud test-aud
active="$WOLTSPACE_WOLTS_DIR/.space/connectors/phone"
before=$(stat -c '%i:%Y:%s' "$cfg")
# The skill for wolts ships beside the connector, where the phone points each session once.
cmp -s native/phone/skill/SKILL.md "$active/skill/SKILL.md"
shared="$WOLTSPACE_WOLTS_DIR/.space/shared-skills/lodge-app/SKILL.md"
cmp -s native/phone/skill/SKILL.md "$shared"
release=$(readlink "$active")
SSL_CERT_FILE=/tmp/issuer.pem /opt/woltspace/tools/woltspace/bin/woltspace serve --no-doctor > /tmp/test-lodge.log 2>&1 &
lodge=$!
trap 'kill "$lodge" 2>/dev/null || true' EXIT
for i in $(seq 1 60); do
    if curl -s -o /dev/null http://127.0.0.1:4398/; then break; fi
    sleep 1
done
for i in $(seq 1 60); do if curl -s -o /dev/null http://127.0.0.1:7777/apps; then break; fi; sleep 1; done
curl -fsS -X POST http://127.0.0.1:7777/apps/native-phone/start >/tmp/app-start || { cat /tmp/test-lodge.log; exit 1; }
app=http://127.0.0.1:4399
for i in $(seq 1 30); do if curl -s -o /dev/null "$app/"; then break; fi; sleep 1; done
host='Host: native-phone.localhost'
out='Cf-Connecting-Ip: 203.0.113.9'  # as every request through the tunnel arrives
# On its own computer the phone opens with no key; another site open in the same browser is given nothing.
test "$(curl -s -o /dev/null -w '%{http_code}' "$app/")" = 200
test "$(curl -s -o /dev/null -w '%{http_code}' "$app/api/state")" = 200
test "$(curl -s -H 'Sec-Fetch-Site: cross-site' -o /dev/null -w '%{http_code}' "$app/api/state")" = 403
# From outside: nothing without a real sign-in for this address.
test "$(curl -s -H "$out" -o /dev/null -w '%{http_code}' "$app/")" = 403
test "$(curl -s -H "$host" -H "$out" -H 'Cf-Access-Authenticated-User-Email: test.owner@gmail.com' -o /dev/null -w '%{http_code}' "$app/api/state")" = 403
for who in wrong-app expired; do
    test "$(curl -s -H "$host" -H "$out" -H "Cf-Access-Jwt-Assertion: $(cat /tmp/$who.jwt)" -o /dev/null -w '%{http_code}' "$app/api/state")" = 403
done
# Who may sign in is the Access policy's decision, not the phone's: any current sign-in for this application is let in.
test "$(curl -s -H "$host" -H "$out" -H "Cf-Access-Jwt-Assertion: $(cat /tmp/other.jwt)" -o /dev/null -w '%{http_code}' "$app/api/state")" = 200
jwt="Cf-Access-Jwt-Assertion: $(cat /tmp/owner.jwt)"
python3 tests/check_access_routes.py "$active" 4399 native-phone.localhost
app=http://127.0.0.1:7777
host='Host: native-phone.localhost:7777'
python3 tests/check_access_routes.py "$active" 7777 native-phone.localhost:7777
# The public Origin survives the proxy's Host rewrite.
post_host="Host: native-phone.localhost"
curl -fsS -H "$post_host" -H "$out" -H "$jwt" -H 'Origin: https://native-phone.localhost' \
    -H 'Content-Type: application/json' -d '{"off":"fixture"}' "$app/api/push" | python3 -c 'import json,sys; assert json.load(sys.stdin)["ok"]'
test "$(curl -s -H "$post_host" -H "$out" -H "$jwt" -H 'Origin: https://other.example.invalid' -d '{}' -o /dev/null -w '%{http_code}' "$app/api/push")" = 403
curl -fsS -H "$host" -H "$out" -H "$jwt" "$app/" > /tmp/index.html
# The built page, with its icon carried inside it.
python3 - "$active/dist/index.html" /tmp/index.html <<'PAGE'
import sys
built, served = (open(p, "rb").read() for p in sys.argv[1:])
head, touch, tail = built.partition(b'<link rel="apple-touch-icon" href="/icon-180.png?v=conch">')
assert touch and served.startswith(head) and served.endswith(tail)
assert b'href="data:image/png;base64,' in served[len(head):len(served) - len(tail)]
PAGE
curl -fsS -H "$host" -H "$out" -H "$jwt" "$app/api/state" > /tmp/state
python3 -c 'import json; s=json.load(open("/tmp/state")); assert s["me"]=="test.owner@gmail.com" and not s.get("messages")'
native/install-phone --wolts-dir "$WOLTSPACE_WOLTS_DIR" --owner test.owner@gmail.com
test "$release" = "$(readlink "$active")"
# A skill someone else put under that name is left as it is.
cp "$shared" /tmp/ours.md
echo "the owner's own" > "$shared"
native/install-phone --wolts-dir "$WOLTSPACE_WOLTS_DIR" --owner test.owner@gmail.com | grep -q 'lodge-app left alone'
grep -qx "the owner's own" "$shared"
# The lodge's notice inside our copy is not a change; an older copy of ours is replaced.
python3 - "$shared" /tmp/ours.md <<'SK'
import sys
ours = open(sys.argv[2]).read()
head, body = ours.split("\n---\n", 1)
open(sys.argv[1], "w").write(head + "\n---\n<!-- WOLTSPACE:LODGE-SKILL-NOTICE:BEGIN -->\nnotice\n<!-- WOLTSPACE:LODGE-SKILL-NOTICE:END -->\n" + body)
SK
cp "$shared" /tmp/noticed.md
native/install-phone --wolts-dir "$WOLTSPACE_WOLTS_DIR" --owner test.owner@gmail.com | grep -q 'lodge-app unchanged'
cmp -s "$shared" /tmp/noticed.md
echo "older text" >> "$shared"
native/install-phone --wolts-dir "$WOLTSPACE_WOLTS_DIR" --owner test.owner@gmail.com | grep -q 'lodge-app written'
cmp -s "$shared" /tmp/ours.md
test "$before" = "$(stat -c '%i:%Y:%s' "$cfg")"
kill -0 "$oldpid"
curl -fsS http://127.0.0.1:4391/ | grep -qx legacy
test "$(stat -c %a "$legacy/history.db")" = 0
chmod 600 "$legacy/history.db"
grep -qx private-history "$legacy/history.db"
echo "Verified regular app startup, the edge's sign-in from outside, the local door, empty phone, repeat install and running independent legacy fixture."
INNER
