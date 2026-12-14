// Loads files the same way in the browser (fetch) and in node (fs), so the
// capture tool renders exactly what the page renders.
export function makeLoader(base) {
  const nodeFS = globalThis.__MSPAWN_FS;            // set by tools/capture.mjs
  const url = (p) => new URL(p, base).href;
  return {
    url,
    async text(p) {
      if (nodeFS) return nodeFS.readFileSync(new URL(url(p)), 'utf8');
      const r = await fetch(url(p)); if (!r.ok) throw new Error(p + ' ' + r.status); return r.text();
    },
    async bytes(p) {
      if (nodeFS) { const b = nodeFS.readFileSync(new URL(url(p))); return b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength); }
      const r = await fetch(url(p)); if (!r.ok) throw new Error(p + ' ' + r.status); return r.arrayBuffer();
    },
    async module(p) { return import(url(p)); },
  };
}
