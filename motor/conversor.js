// Conversao completa dentro do navegador. Nada sai do computador: le a pasta da Steam, monta com as receitas e grava na pasta escolhida.
const AQUI = new URL('.', import.meta.url), REC = new URL('../receitas/', AQUI), IDI = new URL('../idiomas/', AQUI);
export const IDIOMAS = ['pt', 'es', 'de', 'it', 'ru'];
export const suportado = () => 'showDirectoryPicker' in window && typeof WebAssembly === 'object' && 'DecompressionStream' in window;
// ate 4 tentativas: uma queda de rede no meio nao pode parar uma conversao longa
const tenta = async (f) => { for (let k = 0; ; k++) { try { return await f(); } catch (e) { if (!(e instanceof TypeError || e?.message === 'rede') || k === 3) throw e instanceof TypeError ? new Error('rede') : e; await new Promise((ok) => setTimeout(ok, 1000 * 3 ** k)); } } };
const abre = async (u) => { const r = await fetch(u); if (!r.ok) throw new Error('rede'); return r; };
const baixa = (u) => tenta(() => abre(u)), bytes = (u) => tenta(async () => new Uint8Array(await (await abre(u)).arrayBuffer()));

let ficha = null;
export function indice() {
  return ficha ||= (async () => { const b = (await baixa(new URL('indice.json.gz', REC))).body; const I = await new Response(b.pipeThrough(new DecompressionStream('gzip'))).json(); I.num = new Map(I.nome.map((n, i) => [n.toLowerCase(), i])); return I; })().catch((e) => { ficha = null; throw e; });
}

// ---- copia da Steam ----
export async function verifica(lista) {     // lista: [{ caminho, arquivo }]
  const I = await indice(), arq = new Array(I.nome.length); let exe = '', outro = 0;
  for (const { caminho, arquivo } of lista) {
    const c = caminho.replace(/\\/g, '/'), m = /(?:^|\/)packA\/([^/]+\/[^/]+)$/i.exec(c);
    if (m) { const i = I.num.get(m[1].toLowerCase()); if (i !== undefined) { if (arquivo.size === I.fonte[i]) arq[i] = arquivo; else outro++; } } else if (/\.exe$/i.test(c) && !/crash/i.test(c) && c.split('/').length <= 2) exe = c.split('/').pop();
  }
  const conta = (f) => { let a = 0, b = 0; I.nome.forEach((n, i) => { if (f(n)) { b++; if (arq[i]) a++; } }); return [a, b]; }, tem = arq.reduce((s, x) => s + !!x, 0), som = (n) => n.startsWith('wav/'), vid = (n) => n.startsWith('mp4/');
  return { ok: tem === I.nome.length, vazio: !tem && !outro, falta: I.nome.length - tem, outro, exe, audio: conta(som), video: conta(vid), bundles: conta((n) => !som(n) && !vid(n)), arquivos: arq };
}
export const daEntrada = (files) => Array.from(files, (f) => ({ caminho: f.webkitRelativePath || f.name, arquivo: f }));
export async function doArrasto(itens) {    // pasta solta na pagina
  const L = []; const anda = async (e, p) => {
    if (e.isFile) return void L.push({ caminho: p + e.name, arquivo: await new Promise((ok, no) => e.file(ok, no)) });
    const r = e.createReader(); for (;;) { const l = await new Promise((ok, no) => r.readEntries(ok, no)); if (!l.length) break; await Promise.all(l.map((x) => anda(x, `${p}${e.name}/`))); }
  };
  for (const e of itens) await anda(e, ''); return L;
}

// ---- conversao ----
export class Conversao {
  constructor({ arquivos, pasta, idiomas, aviso, obreiros }) { Object.assign(this, { arquivos, pasta, idiomas, aviso }); this.n = obreiros || Math.max(1, Math.min(12, (navigator.hardwareConcurrency || 4) - 1)); this.teto = Math.min(12, navigator.deviceMemory || 4) * 0.35 * 1073741824; this.vivos = new Set(); this.abertos = new Map(); this.parou = false; }
  async parar() { this.parou = true; this.falha?.(new Error('parou')); }
  obreiro(arq, inicio) { const w = new Worker(new URL(arq, AQUI), { type: 'module' }); w.postMessage(inicio); this.vivos.add(w); return w; }
  async rodar() {
    try { return await Promise.race([new Promise((_, no) => { this.falha = no; }), this.tudo()]); }
    finally { this.vivos.forEach((w) => w.terminate()); for (const p of this.abertos.values()) { try { await (await p.w).abort(); } catch { /* ja fechado */ } } }
  }
  async tamanho(d, nome) { try { return (await (await d.getFileHandle(nome)).getFile()).size; } catch { return -1; } }
  async grava(d, nome, dados) { const w = await (await d.getFileHandle(nome, { create: true })).createWritable(); try { await w.write(dados); await w.close(); } catch (e) { w.abort().catch(() => 0); throw e; } }
  async tudo() {
    const t0 = performance.now(), I = this.I = await indice(), [mod, vorbis, shz] = await Promise.all([bytes(new URL('motor.wasm', AQUI)).then((b) => WebAssembly.compile(b)), bytes(new URL('vorbis.bin', REC)), bytes(new URL('shaders.bin', REC))]);
    const { motor } = await import('./motor.js'); let s = 0; this.ini = I.shaders.map((n) => { s += n; return s - n; }); this.shaders = (await motor(mod, vorbis)).remenda(shz, s); this.mod = mod; this.vorbis = vorbis; this.pacs = new Map();
    this.filmes = await this.pasta.getDirectoryHandle('Movie', { create: true }); const prontos = new Set(); for (let i = 0; i < I.paks.length; i++) if (await this.tamanho(this.pasta, `dados${i}.pak`) === I.paks[i]) prontos.add(i);
    const existe = new Set(I.v.flat()), falta = new Set(); for (const v of existe) if (await this.tamanho(this.filmes, `${I.videos[v]}.mp4`) < 1000) falta.add(v);
    const fila = [], resto = I.paks.map(() => 0); this.total = 0; this.feito = 0; let nf = 0;
    I.nome.forEach((_, i) => { this.total += I.tam[i]; const v = I.v[i].some((x) => falta.has(x)), p = !prontos.has(I.pak[i]); if (p) { resto[I.pak[i]]++; fila.push(i); } else { this.feito += I.tam[i]; nf++; if (v) fila.push(i); } });
    fila.sort((a, b) => (I.v[b].length - I.v[a].length) || a - b);       // os videos saem primeiro: a conversao deles e a parte mais longa
    this.base = this.feito; if (nf) this.aviso({ tipo: 'log', texto: 'retoma', n: nf }); this.aviso({ tipo: 'log', texto: 'processos', n: this.n }); this.nf = nf; this.vt = existe.size; this.vp = new Map([...existe].map((v) => [v, falta.has(v) ? 0 : 1])); this.t0 = performance.now(); this.ritmo = new Map();
    this.pendente = 0; this.vfila = []; this.vlivre = 0; this.vesp = falta.size; this.fimb = false; const videos = new Promise((ok) => { this.vok = ok; }); if (!falta.size) this.vok(); this.falta = falta; this.compila = falta.size ? bytes(new URL('ffmpeg-core.wasm', AQUI)).then((b) => WebAssembly.compile(b)) : null; this.compila?.catch(() => 0);
    await this.bundles(fila, resto, prontos); this.fimb = true; this.pegaVideos(); await videos;
    await this.traducoes(); await this.grava(this.pasta, 'dados.idx', await bytes(new URL('dados.idx', REC)));
    let b = 0, n = 0; const soma = async (d) => { for await (const h of d.values()) if (h.kind === 'file') { n++; b += (await h.getFile()).size; } else await soma(h); }; await soma(this.pasta);
    return { segundos: (performance.now() - t0) / 1000, arquivos: n, bytes: b };
  }
  anda(nome) {
    const g = performance.now(); if (g - (this.ult || 0) < 200 && nome) return; this.ult = g; const s = (g - this.t0) / 1000, d = this.I.duracao, fb = this.feito / this.total; let dt = 0, df = 0, maior = 0, n = 0;
    for (const [v, p] of this.vp) { dt += d[v]; df += d[v] * p; maior = Math.max(maior, d[v] * (1 - p)); n += p === 1; }
    const fv = dt ? df / dt : 1, video = this.fimb || fb >= 1, rb = this.feito > this.base ? (this.total - this.feito) * s / (this.feito - this.base) : 0, r = [...this.ritmo.values()], q = r.reduce((a, b) => a + b, 0) / r.length, rv = r.length ? Math.max(maior / q, (dt - df) / q / this.n) : 0;      // q: segundos de video por segundo, em um nucleo
    this.aviso({ tipo: 'andamento', etapa: video ? 'videos' : 'bundles', fracao: fb * 0.7 + fv * 0.3, parte: video ? fv : fb, feito: video ? n : this.nf, total: video ? this.vt : this.I.nome.length, nome: nome || '', resta: s > 8 ? Math.max(rb, rv) : 0 });
  }
  async receita(i) { const I = this.I, r = I.r[i]; if (!this.pacs.has(r)) this.pacs.set(r, bytes(new URL(`r${String(r).padStart(2, '0')}.bin`, REC))); return (await this.pacs.get(r)).slice(I.ro[i], I.ro[i] + I.rz[i]); }
  bundles(fila, resto, prontos) {
    if (!fila.length) return Promise.resolve();
    const I = this.I; let p = 0, uso = 0, ativos = 0, falhas = 0, n = this.n; const refaz = [], livres = [], peso = (i) => I.orig[i] + I.tam[i] + 2 * I.fonte[i] + 6e7;
    return new Promise((ok, no) => {
      const nasce = () => { const w = this.obreiro('obra.js', { modulo: this.mod, vorbis: this.vorbis }); w.onmessage = ({ data }) => chega(w, data).catch(no); w.onerror = (e) => { e.preventDefault(); cai(w, e.message); }; livres.push(w); };
      const cai = (w, m) => { this.vivos.delete(w); w.terminate(); const i = w.i; w.i = undefined; if (i === undefined) return no(new Error(m || 'worker')); ativos--; uso -= w.peso; volta(i, m); nasce(); da(); };
      const volta = (i, m) => { if (++falhas > 40 || refaz.includes(i) || (this.sos ||= new Set()).has(i)) { const e = new Error(m); e.arquivo = I.nome[i]; return no(e); } this.sos.add(i); refaz.push(i); if (n > 1) { n--; this.aviso({ tipo: 'log', texto: 'memoria', n }); } };
      const da = () => {
        while (livres.length && ativos < n && this.pendente < 3e8) {
          let i; if (p < fila.length) i = fila[p]; else if (refaz.length && !ativos) i = refaz[0]; else break;      // o que falhou roda de novo no fim, sozinho
          const q = peso(i); if (ativos && uso + q > this.teto) break; if (p < fila.length) p++; else refaz.shift();
          const w = livres.pop(); w.i = i; w.peso = q; ativos++; uso += q;
          this.receita(i).then((r) => w.postMessage({ i, arquivo: this.arquivos[i], receita: r, n: I.n[i], m: I.m[i], tam: I.tam[i], h: I.h[i], soVideo: prontos.has(I.pak[i]), shaders: I.d[i].map((k) => this.shaders.slice(this.ini[k], this.ini[k] + I.shaders[k])) })).catch(no);
        }
        if (p >= fila.length && !refaz.length && !ativos && !this.pendente) { this.vivos.forEach((w) => { if (livres.includes(w)) { w.terminate(); this.vivos.delete(w); } }); ok(); }
      };
      const chega = async (w, d) => {
        const i = d.i; w.i = undefined; ativos--; uso -= w.peso; livres.push(w); if (d.erro) { volta(i, d.erro); return da(); }
        for (const v of d.videos) if (this.falta.has(v.nome)) { this.vfila.push(v); this.falta.delete(v.nome); } this.pegaVideos();
        if (d.dados) {
          const k = I.pak[i]; this.pendente += I.tam[i]; da(); if (!this.abertos.has(k)) this.abertos.set(k, { w: this.pasta.getFileHandle(`dados${k}.pak`, { create: true }).then((h) => h.createWritable()).then(async (x) => { await x.truncate(I.paks[k]); return x; }) });
          const a = await this.abertos.get(k).w; await a.write({ type: 'write', position: I.pos[i] * 2048, data: d.dados });
          if (!--resto[k]) { await a.close(); this.abertos.delete(k); if (await this.tamanho(this.pasta, `dados${k}.pak`) !== I.paks[k]) throw new Error('disco'); this.aviso({ tipo: 'log', texto: 'pak', nome: `dados${k}.pak` }); }
          this.pendente -= I.tam[i]; this.feito += I.tam[i]; this.nf++; this.anda(I.nome[i]);
        }
        da();
      };
      for (let k = 0; k < this.n; k++) nasce(); da();
    });
  }
  pegaVideos() {
    const max = this.fimb ? this.n : Math.max(1, Math.floor(this.n / 3));
    while (this.vfila.length && this.vlivre < max) {
      this.vfila.sort((a, b) => b.webm.size - a.webm.size); const v = this.vfila.shift(), nome = `${this.I.videos[v.nome]}.mp4`; this.vlivre++;
      this.compila.then((modulo) => {
        const w = this.obreiro('video.js', { modulo }); w.onerror = (e) => this.falha(new Error(`${nome}: ${e.message}`));
        w.onmessage = async ({ data: d }) => { try { if (d.parte !== undefined) { this.vp.set(v.nome, d.parte * 0.99); if (d.parte > 0.02) this.ritmo.set(v.nome, this.I.duracao[v.nome] * d.parte / d.seg); return this.anda(this.fimb ? nome : 0); } if (d.erro) throw new Error(`${nome}: ${d.erro}`); w.terminate(); this.vivos.delete(w); await this.grava(this.filmes, nome, d.mp4); this.vp.set(v.nome, 1); this.vlivre--; this.aviso({ tipo: 'log', texto: 'video', nome }); this.anda(); if (!--this.vesp) this.vok(); else this.pegaVideos(); } catch (e) { this.falha(e); } };
        w.postMessage({ i: v.nome, webm: v.webm });
      }).catch((e) => this.falha(e));
    }
  }
  async traducoes() {
    if (!this.idiomas.length) return; const d = await this.pasta.getDirectoryHandle('idiomas', { create: true }), L = ['chaves.bin', 'vozes.bin', 'idiomas.idx', 'idiomas.pak', ...this.idiomas.map((i) => `${i}.bin`)]; let k = 0;
    for (const x of L) { this.aviso({ tipo: 'andamento', etapa: 'idiomas', fracao: 0.995, parte: k / L.length, feito: k++, total: L.length, nome: x, resta: 0 }); await tenta(async () => { const r = await abre(new URL(x, IDI)), w = await (await d.getFileHandle(x, { create: true })).createWritable(); await r.body.pipeTo(w); }); }
    for (const i of IDIOMAS) if (!this.idiomas.includes(i)) await d.removeEntry(`${i}.bin`).catch(() => 0);
  }
}
