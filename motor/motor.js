// Liga o motor.wasm; igual no navegador e no Node
const nada = () => 0;
export async function motor(modulo, vorbis) {
  const w = (await WebAssembly.instantiate(modulo, { wasi_snapshot_preview1: { fd_close: nada, fd_fdstat_get: nada, fd_seek: nada, fd_write: nada } })).exports;
  w._initialize?.();
  const poe = (b) => { const p = w.aloca(b.length) >>> 0; if (!p) throw new Error('memoria'); new Uint8Array(w.memory.buffer).set(b, p); return p; };
  const m32 = (p, n) => new Int32Array(w.memory.buffer, p >>> 0, n);
  w.vorbis_tabela(poe(vorbis));
  return {
    w, usado: () => w.memory.buffer.byteLength,
    // j: { fonte, receita, n, m, tam, shaders: [Uint8Array], h } -> { dados, resumo, videos: [{ nome, dados }] }
    monta(j) {
      const a = poe(j.fonte), z = poe(j.receita); let t = 0; const tab = new Uint32Array(j.shaders.length * 2);
      j.shaders.forEach((s, i) => { tab[2 * i] = t; tab[2 * i + 1] = s.length; t += s.length; });
      const d = w.aloca(t) >>> 0; j.shaders.forEach((s, i) => new Uint8Array(w.memory.buffer).set(s, d + tab[2 * i])); const dt = poe(new Uint8Array(tab.buffer));
      const r = w.monta(a, j.fonte.length, z, j.receita.length, j.n, j.m, j.tam, d, dt); [a, z, d, dt].forEach((p) => w.solta(p));
      if (r) throw new Error('motor ' + r);
      const o = w.saida() >>> 0, dados = new Uint8Array(w.memory.buffer, o, j.tam), nv = w.nvideos(), v = [], q = nv ? m32(w.videos(), nv * 3) : []; const or = w.aberto() >>> 0;
      for (let i = 0; i < nv; i++) v.push({ nome: q[3 * i + 2], dados: new Uint8Array(w.memory.buffer, or + (q[3 * i] >>> 0), q[3 * i + 1]) });
      return { dados, resumo: w.resumo(o, j.tam) >>> 0, videos: v };
    },
    remenda(z, n) { const a = poe(z), d = w.aloca(n) >>> 0, r = w.remenda(a, 0, a, z.length, d, n); if (r !== n) throw new Error('zstd ' + r); const x = new Uint8Array(w.memory.buffer, d, n).slice(); w.solta(a); w.solta(d); return x; },
    ops() { const p = w.operacoes() >>> 0, n = m32(p, 1)[0], W = m32(p + 4, n), o = []; for (let i = 0; i < n; i += W[i] + 1) o.push(Array.from(W.subarray(i + 1, i + 1 + W[i]))); return o; },
  };
}
