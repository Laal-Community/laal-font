// Laal voice typing: TinyASR (Telegram, Apache 2.0) in WebAssembly, one thread, Persian model.
// Messages in: {type:"init", wasm, vad, model} · {type:"start"} · {type:"audio", x: Float32Array 16 kHz} · {type:"stop"}
// Messages out: {type:"ready"} · {type:"events", ev} · {type:"stopped"} · {type:"error", text}
let x = null, MEM = null, M = 0, S = 0;
const mem = () => new Uint8Array(MEM.buffer);
function str(p) { if (!p) return null; const m = mem(); let e = p; while (m[e]) e++; return new TextDecoder().decode(m.slice(p, e)); }
function put(b) { const p = x.tinyasr_alloc(b.length); mem().set(b, p); return [p, b.length]; }
function free([p, n]) { x.tinyasr_dealloc(p, n); }
function withPcm(a, f) {
  const p = x.tinyasr_alloc(a.length * 4);
  new Float32Array(MEM.buffer, p, a.length).set(a);
  try { return f(p); } finally { x.tinyasr_dealloc(p, a.length * 4); }
}
function finish() {
  if (!S) return;
  const ev = JSON.parse(str(x.tinyasr_session_finish(S)));
  x.tinyasr_session_free(S); S = 0;
  postMessage({ type: "events", ev });
}
self.onmessage = ev => {
  const m = ev.data;
  try {
    if (m.type === "init") {
      const now = () => performance.now() / 1000;
      x = new WebAssembly.Instance(new WebAssembly.Module(m.wasm), { env: { now } }).exports;
      MEM = x.memory;
      const a = put(new Uint8Array(m.model)), v = put(new Uint8Array(m.vad)), err = x.tinyasr_alloc(256);
      M = x.tinyasr_load(a[0], a[1], v[0], v[1], err, 256);
      free(a); free(v);
      const e = str(err); x.tinyasr_dealloc(err, 256);
      if (!M) throw new Error(e || "could not load the model");
      postMessage({ type: "ready" });
    } else if (m.type === "start") {
      finish();
      const l = put(new TextEncoder().encode("fa\0")), err = x.tinyasr_alloc(512);
      mem()[err] = 0;
      S = x.tinyasr_session_new(M, l[0], x.tinyasr_clock(), 1, 0, err, 512);
      const e = str(err); free(l); x.tinyasr_dealloc(err, 512);
      if (!S) throw new Error(e || "could not start");
    } else if (m.type === "audio") {
      if (S) postMessage({ type: "events", ev: JSON.parse(str(withPcm(m.x, p => x.tinyasr_session_push(S, p, m.x.length)))) });
    } else if (m.type === "stop") {
      finish(); postMessage({ type: "stopped" });
    }
  } catch (err) { postMessage({ type: "error", text: String(err && err.message || err) }); }
};
