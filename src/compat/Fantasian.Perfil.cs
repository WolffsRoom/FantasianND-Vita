// Perfil do quadro no aparelho: quanto custa cada etapa do laco da engine (PlayerLoop), cada camera e cada thread.
// Liga com ux0:data/FANTASIAN/medir. O mesmo codigo roda no Vita3K, para comparar os dois.
using System;
using System.Collections.Generic;
using System.IO;
using System.Runtime.InteropServices;
using System.Text;
using UnityEngine;
using UnityEngine.Experimental.LowLevel;

namespace Fantasian.Port {
    public static class Perfil {
        [DllImport("__Internal")] static extern uint FantasianAgora();                  // microssegundos
        [DllImport("__Internal")] static extern int FantasianCpu(uint[] saida);         // CPU usada por thread, em microssegundos: principal, desenho, tarefas
        [DllImport("__Internal")] static extern void FantasianLimpezas(int manter, uint[] saida); static uint limpUs; static readonly uint[] limp = new uint[3];
        public static string Limpezas() { FantasianLimpezas(0, limp); var r = limp[0] + " feitas, " + limp[1] + " dispensadas, +" + (limp[2] - limpUs) / 1000 + " ms"; limpUs = limp[2]; return r; }
        [DllImport("__Internal")] static extern void FantasianRelogios(int cpu, int barramento, int gpu, int xbar, int[] saida);
        static readonly List<string> nomes = new List<string>(); static uint[] soma = new uint[256]; static uint ultimo; static bool ligado;
        static readonly uint[] cpu0 = new uint[3], cpu1 = new uint[3];
        static readonly Dictionary<string, uint[]> extras = new Dictionary<string, uint[]>();
        static uint cam0;

        /// Clocks do console. Sem isto o player fica no modo de energia padrao (CPU 333, GPU 111 MHz).
        public static string Relogios() {
            int c = 444, b = 222, g = 222, x = 166; var s = new int[9];
            try { if (File.Exists("ux0:data/FANTASIAN/relogios")) { var p = File.ReadAllText("ux0:data/FANTASIAN/relogios").Split(' '); c = int.Parse(p[0]); b = int.Parse(p[1]); g = int.Parse(p[2]); x = int.Parse(p[3]); } } catch (Exception) { }
            FantasianRelogios(c, b, g, x, s);
            return "relogios: cpu " + s[0] + " -> " + s[4] + ", barramento " + s[1] + " -> " + s[5] + ", gpu " + s[2] + " -> " + s[6] + ", xbar " + s[3] + " -> " + s[7] + " MHz, desde " + s[8] + " ms";
        }

        static void Marca(int k) { uint a = FantasianAgora(); soma[k] += a - ultimo; ultimo = a; }
        static PlayerLoopSystem Marcador(string nome) {
            int k = nomes.Count; nomes.Add(nome); return new PlayerLoopSystem { type = typeof(Perfil), updateDelegate = () => Marca(k) };
        }
        public static void Ligar() {
            if (ligado) return; ligado = true;
            try {
                var raiz = PlayerLoop.GetDefaultPlayerLoop(); var fases = raiz.subSystemList;
                for (int i = 0; i < fases.Length; i++) {
                    var l = new List<PlayerLoopSystem>(); string f = fases[i].type != null ? fases[i].type.Name : "?"; l.Add(Marcador(f + "/-"));
                    if (fases[i].subSystemList != null) foreach (var s in fases[i].subSystemList) { l.Add(s); l.Add(Marcador(f + "/" + (s.type != null ? s.type.Name : "?"))); }
                    fases[i].subSystemList = l.ToArray();
                }
                raiz.subSystemList = fases; ultimo = FantasianAgora(); PlayerLoop.SetPlayerLoop(raiz);
                Camera.onPreCull += c => { cam0 = FantasianAgora(); }; Camera.onPostRender += c => Soma("cam " + c.name, FantasianAgora() - cam0);
                FantasianCpu(cpu0); Registro.Linha("[perfil] ligado, " + nomes.Count + " marcas");
            } catch (Exception e) { Registro.Linha("[perfil] falhou: " + e); }
        }
        public static void Fim(string nome, uint ini) { Soma(nome, FantasianAgora() - ini); }
        public static uint Agora() { return FantasianAgora(); }
        public static void Soma(string nome, uint us) { if (!ligado) return; uint[] v; if (!extras.TryGetValue(nome, out v)) extras[nome] = v = new uint[2]; v[0] += us; v[1]++; }
        static readonly List<KeyValuePair<uint, string>> ord = new List<KeyValuePair<uint, string>>();
        /// ms por quadro na janela que passou; zera.
        public static void Relatar(int quadros) {
            if (!ligado || quadros < 1) return; var b = new StringBuilder("[perfil] ms/quadro:"); float q = 1000f * quadros;
            if (FantasianCpu(cpu1) > 0) { b.Append(" CPU principal ").Append(((cpu1[0] - cpu0[0]) / q).ToString("0.0")).Append(", desenho ").Append(((cpu1[1] - cpu0[1]) / q).ToString("0.0")).Append(", tarefas ").Append(((cpu1[2] - cpu0[2]) / q).ToString("0.0")).Append(" |"); Array.Copy(cpu1, cpu0, 3); }
            ord.Clear(); for (int i = 0; i < nomes.Count; i++) { if (soma[i] / q >= 0.15f) ord.Add(new KeyValuePair<uint, string>(soma[i], nomes[i])); soma[i] = 0; }
            ord.Sort((x, y) => y.Key.CompareTo(x.Key)); foreach (var o in ord) b.Append(' ').Append(o.Value).Append(' ').Append((o.Key / q).ToString("0.0"));
            ord.Clear(); foreach (var e in extras) if (e.Value[0] / q >= 0.05f) ord.Add(new KeyValuePair<uint, string>(e.Value[0], e.Key + " x" + (e.Value[1] / (float)quadros).ToString("0.#"))); extras.Clear();
            ord.Sort((x, y) => y.Key.CompareTo(x.Key)); if (ord.Count > 0) b.Append(" ||"); foreach (var o in ord) b.Append(' ').Append(o.Value).Append(' ').Append((o.Key / q).ToString("0.0"));
            Registro.Linha(b.ToString()); Gpu(quadros);
        }
        [DllImport("__Internal")] static extern int FantasianGpu(int[] s, int ligar); [DllImport("__Internal")] static extern void FantasianCenas(int[] s); static readonly int[] cn = new int[2]; [DllImport("__Internal")] static extern int FantasianGpuProgramas(int[] s); static readonly int[] gs = new int[3 + 6 * 48], gp = new int[5 * 96]; static int gpuLigada; static string gpuAntes = "";
        /// Tempo de GPU por cena do GXM: "gpu total X ms; fila Y ms" e uma linha por cena (tamanho, desenhos, indices, shader mais longo, ms).
        static void Gpu(int quadros) {
            if (gpuLigada == 0) gpuLigada = FantasianGpu(gs, 1) >= 0 ? 1 : -1; if (gpuLigada < 0) return; int n = FantasianGpu(gs, 0); if (n <= 0 || gs[0] <= 0) return; float q = 1000f * gs[0], t = 0; var b = new StringBuilder(); string forma = "";
            for (int i = 0; i < n; i++) { int o = 3 + 6 * i; t += gs[o + 4] / q; b.Append(" [").Append(i).Append(' ').Append(gs[o] >> 16).Append('x').Append(gs[o] & 0xFFFF).Append(" d").Append(gs[o + 1]).Append(" i").Append(gs[o + 2]).Append(" s").Append(gs[o + 3]).Append(": ").Append((gs[o + 4] / q).ToString("0.0")).Append(']'); forma += gs[o] + "/" + gs[o + 1] + " "; }
            FantasianCenas(cn); Registro.Linha("[gpu] total " + t.ToString("0.0") + " ms/quadro, espera na fila " + (gs[1] / q).ToString("0.0") + ", cenas " + n + " (juntas " + (cn[0] / (float)gs[0]).ToString("0.0") + ", vazias " + (cn[1] / (float)gs[0]).ToString("0.0") + ")" + ":" + b);
            if (forma == gpuAntes || !File.Exists("ux0:data/FANTASIAN/gpu")) return; gpuAntes = forma; int m = FantasianGpuProgramas(gp); b.Length = 0; for (int i = 0; i < m; i++) b.Append(' ').Append(gp[5 * i]).Append(':').Append(gp[5 * i + 1].ToString("x8")).Append(" s").Append(gp[5 * i + 2]).Append(" x").Append(gp[5 * i + 3]).Append(" i").Append(gp[5 * i + 4]).Append(';'); Registro.Linha("[gpu] programas" + b);
        }
    }
}
