Install requirements.txt in the connector’s own Python environment to enable Web Push. Include sw.js next to phone_connector.py. In a browser that supports Web Push, sign in at the native phone’s HTTPS origin and enable notifications there. Subscriptions belong to that browser and origin.

A session can react by sending a text notification on its chat route containing just `/react last 🎉` or `/react MESSAGE_ID 👍`. “last” selects the latest owner message in that conversation. Use `-` in place of the emoji to remove the reaction. The phone takes the sender identity from the lodge’s send frame. Owner reactions on wolt messages notify the original writing session.

When installing on a lodge with #714, use connector.json. On an earlier lodge, copy connector.pre-714.json as connector.json into the installed connector folder. Older lodges reject an unknown manifest capability before starting the connector. In that mode unidentified notifications carry a chat notice and cannot change the reply session based on their text.

The socket restart test covers owner-to-lodge event replay using its existing event ID. In the reverse direction, two notify calls can produce identical words from the same writer. After an ambiguous outgoing result, check the chat before retrying. A retry can create another bubble.

A session can send an HTML page with `notify --file board.html`. The phone shows it in the existing sealed page viewer. Sending the same filename from that session into the same chat updates the original card and keeps the board’s changes. HTML above 300,000 bytes is an ordinary attachment. Inside the page, use `window.shellphone.change(op)` and `window.shellphone.onChange(fn)` for the confirmed board. The writing session can post a JSON operation by sending `/page-change PAGE_ID JSON` on the same chat route. The card’s “Open in a new tab” link contains the page ID.

From the checkout, with the lodge’s Python launcher and uv on PATH, install into an existing data root:

    native/install-phone --wolts-dir /path/to/wolts

The installer includes the built page and Web Push dependencies, selects the manifest supported by the installed core, and enables the phone on port 4493 by default, with the app in front of it on port 4392. Use `--port` and `--app-port` to choose others. For trusted sites, supply `--lodge-url` with the lodge's own origin. The phone's public address is the lodge's own (see the README at the top); `--phone-url` writes down another one. Start the lodge to load a new connector plan. Repeating the command preserves phone data and reports whether files or settings changed. An existing manually installed connector is reported for review before replacement.
