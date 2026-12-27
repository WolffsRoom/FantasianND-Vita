// Um operario: recebe o bundle da copia da pessoa e a receita, devolve o bundle do Vita
import { motor } from './motor.js';
let modulo, vorbis, m = null;
onmessage = async ({ data: j }) => {
  if (j.modulo) { modulo = j.modulo; vorbis = j.vorbis; return; }
  for (let vez = 0; ; vez++) {
    try {
      m ||= await motor(modulo, vorbis);
      const r = m.monta({ ...j, fonte: new Uint8Array(await j.arquivo.arrayBuffer()) });
      if (r.resumo !== j.h) throw new Error('resumo');
      const videos = r.videos.map((v) => ({ nome: v.nome, webm: new Blob([v.dados]) })), dados = j.soVideo ? null : r.dados.slice().buffer;
      if (m.usado() > 5e8) m = null;
      postMessage({ i: j.i, dados, videos }, dados ? [dados] : []); return;
    } catch (e) { m = null; if (vez) { postMessage({ i: j.i, erro: String(e?.message || e) }); return; } await new Promise((ok) => setTimeout(ok, 500)); }
  }
};
