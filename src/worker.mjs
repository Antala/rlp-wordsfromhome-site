// SPDX-License-Identifier: AGPL-3.0-only
// Answers byte-range requests for the assets routed here, as static assets alone return the
// whole file, and Safari will not play a video from a server that does that.
export default {
  async fetch(request, env) {
    const asset = await env.ASSETS.fetch(request);
    if (asset.status !== 200) {
      return asset;
    }

    const headers = new Headers(asset.headers);
    headers.set("accept-ranges", "bytes");
    const range = request.headers.get("range");
    // A range is valid only against the version it was asked of, which only a strong tag pins down,
    // so a stale or weak If-Range gets the whole file.
    const ifRange = request.headers.get("if-range");
    const stale = ifRange !== null && (ifRange.startsWith("W/") || ifRange !== asset.headers.get("etag"));
    if (request.method !== "GET" || !range || stale) {
      return new Response(asset.body, { status: 200, headers });
    }

    // The body is read decoded, so no encoding the asset was stored with applies to the slice.
    headers.delete("content-encoding");
    const body = await asset.arrayBuffer();
    const size = body.byteLength;
    const bounds = parseRange(range, size);
    if (bounds === null) {
      return new Response(body, { status: 200, headers });
    }
    if (bounds === "unsatisfiable") {
      headers.delete("content-type");
      headers.delete("content-length");
      headers.set("content-range", `bytes */${size}`);
      return new Response(null, { status: 416, headers });
    }

    const [start, end] = bounds;
    headers.set("content-range", `bytes ${start}-${end}/${size}`);
    headers.set("content-length", String(end - start + 1));
    return new Response(body.slice(start, end + 1), { status: 206, headers });
  },
};

// Returns the inclusive [start, end] of a single byte range, "unsatisfiable" when no byte of the
// file is in it, or null for anything else, which is served whole.
function parseRange(range, size) {
  const match = /^bytes=(\d*)-(\d*)$/.exec(range.trim());
  if (!match || (match[1] === "" && match[2] === "")) {
    return null;
  }
  if (size === 0) {
    return "unsatisfiable";
  }

  if (match[1] === "") {
    const length = Number(match[2]);
    if (length === 0) {
      return "unsatisfiable";
    }
    return [Math.max(size - length, 0), size - 1];
  }

  const start = Number(match[1]);
  const end = match[2] === "" ? size - 1 : Math.min(Number(match[2]), size - 1);
  if (start >= size) {
    return "unsatisfiable";
  }
  if (end < start) {
    return null;
  }
  return [start, end];
}
