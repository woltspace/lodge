// Real React components in a disposable DOM. No lodge, network, or saved data.
import test from 'node:test';
import assert from 'node:assert/strict';
import { JSDOM } from 'jsdom';
import React, { act } from 'react';
import { createServer } from 'vite';

const dom = new JSDOM('<!doctype html><html><body></body></html>', { url: 'https://lodge.example/' });
for (const key of ['window', 'document', 'navigator', 'HTMLElement', 'Node', 'Event', 'MouseEvent'])
  Object.defineProperty(globalThis, key, { value: dom.window[key], configurable: true });
globalThis.IS_REACT_ACT_ENVIRONMENT = true;
const { createRoot } = await import('react-dom/client');
const vite = await createServer({ server: { middlewareMode: true }, appType: 'custom', logLevel: 'error' });
const { PageTile, LinkAsk } = await vite.ssrLoadModule('/src/Page.tsx');
await vite.close();

async function mount(t, element) {
  const host = document.createElement('div');
  document.body.append(host);
  const root = createRoot(host);
  await act(async () => root.render(element));
  t.after(async () => { await act(async () => root.unmount()); host.remove(); });
  return host;
}
async function click(el) { await act(async () => el.dispatchEvent(new MouseEvent('click', { bubbles: true }))); }

test('a page tile shows its title and opens that page', async (t) => {
  const opened = [];
  const host = await mount(t, React.createElement(PageTile, {
    m: { page: { id: 'page-1', title: 'A page', line: 'A note', v: 3 } },
    ctx: { openPage: (id) => opened.push(id) },
  }));
  assert.match(host.textContent, /A page/);
  assert.match(host.textContent, /page · v3/);
  await click(host.querySelector('button'));
  assert.deepEqual(opened, ['page-1']);
});

test('the link prompt shows the destination and cancel closes it', async (t) => {
  let closed = 0;
  const host = await mount(t, React.createElement(LinkAsk, { url: 'https://example.org/a?q=1', close: () => closed++ }));
  const dialog = host.querySelector('[role="dialog"]');
  assert.match(dialog.textContent, /example\.org/);
  const link = dialog.querySelector('a');
  assert.equal(link.href, 'https://example.org/a?q=1');
  assert.equal(link.target, '_blank');
  assert.equal(link.rel, 'noopener noreferrer');
  await click(dialog.querySelector('button'));
  assert.equal(closed, 1);
});
