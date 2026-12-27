// Cutscenes: WebM da Steam -> H.264 que o decodificador do Vita aceita, com o ffmpeg em WebAssembly
import cria from './ffmpeg-core.js';
let modulo;
const abre = () => cria({ instantiateWasm: (im, ok) => { WebAssembly.instantiate(modulo, im).then((x) => ok(x, modulo)); return {}; } });
onmessage = async ({ data: j }) => {
  if (j.modulo) { modulo = j.modulo; return; }
  try {
    const f = await abre(); let texto = '', total = 0;
    f.setLogger(({ message: s }) => {
      if (!total) { texto += s + '\n'; const d = /Duration: (\d+):(\d+):([\d.]+)/.exec(s); if (d) total = d[1] * 3600 + d[2] * 60 + +d[3]; } else if (texto.length < 20000) texto += s + '\n';
          });
    let ini = 0, ult = 0; f.setProgress(({ time }) => { const g = performance.now(); if (ini && total && time > 0 && g - ult > 500) { ult = g; postMessage({ i: j.i, parte: Math.min(1, time / 1e6 / total), seg: (g - ini) / 1000 }); } });
    f.FS.writeFile('e.webm', new Uint8Array(await j.webm.arrayBuffer())); f.exec('-hide_banner', '-i', 'e.webm'); const som = /Stream .*Audio/.test(texto) ? ['-c:a', 'aac', '-b:a', '128k', '-ar', '48000', '-ac', '2'] : ['-an'];
    ini = performance.now(); const r = f.exec('-y', '-nostdin', '-i', 'e.webm', '-vf', 'scale=960:544:flags=lanczos,vflip,format=yuv420p', '-r', '30', '-c:v', 'libx264', '-profile:v', 'main', '-level', '3.1', '-preset', j.preset || 'medium', '-crf', '23',
      '-maxrate', '2500k', '-bufsize', '2500k', '-refs', '2', '-bf', '1', '-g', '60', ...som, '-video_track_timescale', '1000', '-movflags', '+faststart', 's.mp4');
    if (r) throw new Error('ffmpeg ' + r + ' ' + texto.slice(-300));
    const b = f.FS.readFile('s.mp4'); postMessage({ i: j.i, mp4: b.buffer }, [b.buffer]);
  } catch (e) { postMessage({ i: j.i, erro: String(e?.message || e) }); }
};
