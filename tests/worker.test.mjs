// SPDX-License-Identifier: AGPL-3.0-only
import assert from "node:assert/strict";
import { test } from "node:test";

import worker from "../src/worker.mjs";

const body = new Uint8Array(Array.from({ length: 1000 }, (_, index) => index % 256));

const env = {
  ASSETS: {
    async fetch(request) {
      const path = new URL(request.url).pathname;
      if (path === "/review/empty.mp4") {
        return new Response(new Uint8Array(0), { headers: { "content-type": "video/mp4" } });
      }
      if (path === "/review/weak.mp4") {
        return new Response(body, { headers: { "content-type": "video/mp4", etag: 'W/"v1"' } });
      }
      if (path !== "/review/ios.mp4") {
        return new Response("not found", { status: 404 });
      }
      if (request.headers.get("if-none-match") === '"v1"') {
        return new Response(null, { status: 304, headers: { etag: '"v1"' } });
      }
      return new Response(request.method === "HEAD" ? null : body, {
        headers: { "content-type": "video/mp4", "x-content-type-options": "nosniff", etag: '"v1"' },
      });
    },
  },
};

function get(path, range, init = {}) {
  const headers = { ...(range ? { range } : {}), ...init.headers };
  return worker.fetch(new Request(`https://example.test${path}`, { ...init, headers }), env);
}

test("a plain GET returns the whole file and advertises ranges", async () => {
  const response = await get("/review/ios.mp4");
  assert.equal(response.status, 200);
  assert.equal(response.headers.get("accept-ranges"), "bytes");
  assert.deepEqual(new Uint8Array(await response.arrayBuffer()), body);
});

test("a bounded range returns 206 with those bytes", async () => {
  const response = await get("/review/ios.mp4", "bytes=0-99");
  assert.equal(response.status, 206);
  assert.equal(response.headers.get("content-range"), "bytes 0-99/1000");
  assert.equal(response.headers.get("content-length"), "100");
  assert.equal(response.headers.get("content-type"), "video/mp4");
  assert.equal(response.headers.get("x-content-type-options"), "nosniff");
  assert.deepEqual(new Uint8Array(await response.arrayBuffer()), body.slice(0, 100));
});

test("an open-ended range returns the tail", async () => {
  const response = await get("/review/ios.mp4", "bytes=990-");
  assert.equal(response.status, 206);
  assert.equal(response.headers.get("content-range"), "bytes 990-999/1000");
  assert.deepEqual(new Uint8Array(await response.arrayBuffer()), body.slice(990));
});

test("a suffix range returns the last bytes", async () => {
  const response = await get("/review/ios.mp4", "bytes=-10");
  assert.equal(response.status, 206);
  assert.equal(response.headers.get("content-range"), "bytes 990-999/1000");
  assert.deepEqual(new Uint8Array(await response.arrayBuffer()), body.slice(990));
});

test("an end past the file is clamped to its last byte", async () => {
  const response = await get("/review/ios.mp4", "bytes=900-5000");
  assert.equal(response.status, 206);
  assert.equal(response.headers.get("content-range"), "bytes 900-999/1000");
});

test("a range starting past the file is unsatisfiable", async () => {
  const response = await get("/review/ios.mp4", "bytes=1000-");
  assert.equal(response.status, 416);
  assert.equal(response.headers.get("content-range"), "bytes */1000");
  assert.equal(response.headers.get("x-content-type-options"), "nosniff");
});

test("an If-Range that matches returns the range, and one that does not returns the whole file", async () => {
  const current = await get("/review/ios.mp4", "bytes=0-99", { headers: { "if-range": '"v1"' } });
  assert.equal(current.status, 206);
  const stale = await get("/review/ios.mp4", "bytes=0-99", { headers: { "if-range": '"v0"' } });
  assert.equal(stale.status, 200);
  assert.equal((await stale.arrayBuffer()).byteLength, 1000);
});

test("a weak If-Range never matches", async () => {
  const response = await get("/review/weak.mp4", "bytes=0-99", { headers: { "if-range": 'W/"v1"' } });
  assert.equal(response.status, 200);
});

test("any range of an empty file is unsatisfiable", async () => {
  const response = await get("/review/empty.mp4", "bytes=-10");
  assert.equal(response.status, 416);
  assert.equal(response.headers.get("content-range"), "bytes */0");
});

test("a HEAD advertises ranges without a body", async () => {
  const response = await get("/review/ios.mp4", "bytes=0-99", { method: "HEAD" });
  assert.equal(response.status, 200);
  assert.equal(response.headers.get("accept-ranges"), "bytes");
  assert.equal(response.body, null);
});

test("a not-modified answer is passed through", async () => {
  const response = await get("/review/ios.mp4", "bytes=0-99", { headers: { "if-none-match": '"v1"' } });
  assert.equal(response.status, 304);
});

test("a malformed or multi-part range returns the whole file", async () => {
  for (const range of ["bytes=abc", "bytes=0-1,5-6", "items=0-1", "bytes=5-2"]) {
    const response = await get("/review/ios.mp4", range);
    assert.equal(response.status, 200, range);
    assert.equal((await response.arrayBuffer()).byteLength, 1000, range);
  }
});

test("a missing file is passed through", async () => {
  const response = await get("/review/missing.mp4", "bytes=0-99");
  assert.equal(response.status, 404);
});
