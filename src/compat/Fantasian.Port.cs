// Identificacao do port. A versao fica so aqui: menu, VPK e PORT_STATUS partem deste valor.
using System;
using System.IO;
using System.Runtime.InteropServices;
using UnityEngine;
using UnityEngine.UI;
using Object = UnityEngine.Object;

namespace Fantasian.Port {
    public static class PortInfo {
        public const string Autor = "Wolff";
        public const string Versao = "0.20-beta";
        public const string Build = "2412-5";      // so no log: identifica o VPK de onde veio

        /// Chamado pelo TitleUIController logo depois de preencher a versao do jogo: repete o mesmo
        /// texto (fonte, tamanho, cor, sombra e fade) espelhado no canto esquerdo.
        public static void Assinar(Text versao) {
            var origem = versao.rectTransform; const string nome = "PortVersionText";
            if (origem.parent.Find(nome) != null) return;
            var novo = Object.Instantiate(versao, origem.parent, false); novo.name = nome;
            novo.transform.SetSiblingIndex(origem.GetSiblingIndex() + 1);
            var r = novo.rectTransform;
            r.anchorMin = new Vector2(1f - origem.anchorMax.x, origem.anchorMin.y);
            r.anchorMax = new Vector2(1f - origem.anchorMin.x, origem.anchorMax.y);
            r.pivot = new Vector2(1f - origem.pivot.x, origem.pivot.y);
            r.anchoredPosition = new Vector2(-origem.anchoredPosition.x, origem.anchoredPosition.y);
            novo.alignment = TextAnchor.MiddleLeft;
            novo.text = "by " + Autor + " - v" + Versao;
            novo.gameObject.AddComponent<MesmaFonte>().origem = versao;
        }
    }

    /// Vita: tudo que a Unity registra vai para ux0:data/FANTASIAN/log.txt (o anterior vira log-anterior.txt).
    public static class Registro {
        static StreamWriter saida; static readonly object trava = new object(); static int repetidas; static string ultima;
        public static void Iniciar() {
            if (Application.platform == RuntimePlatform.PSP2) FantasianPrepararColetor(10);
            if (Application.platform != RuntimePlatform.PSP2 || saida != null) return;
            const string pasta = "ux0:data/FANTASIAN/";
            try {
                if (!Directory.Exists(pasta)) Directory.CreateDirectory(pasta);
                if (File.Exists(pasta + "log.txt")) File.Copy(pasta + "log.txt", pasta + "log-anterior.txt", true);
                saida = new StreamWriter(pasta + "log.txt", false) { AutoFlush = true };
                saida.WriteLine("FANTASIAN Vita v" + PortInfo.Versao + " build " + PortInfo.Build + " " + DateTime.Now.ToString("yyyy-MM-dd HH:mm:ss") + " Unity " + Application.unityVersion);
                saida.WriteLine("memoria " + SystemInfo.systemMemorySize + " MB, video " + SystemInfo.graphicsMemorySize + " MB, " + SystemInfo.graphicsDeviceName);
                Application.logMessageReceivedThreaded += Gravar;
            } catch (Exception e) { saida = null; FantasianEscrever("log.txt: " + e); Application.logMessageReceivedThreaded += Gravar; }
            Linha(Perfil.Relogios()); { int so = FantasianSombrasLigar(); Linha("shaders reescritos: " + (so > 0 ? so + " disponiveis" : so == 0 ? "desligados" : "erro " + so)); } Memoria("inicio");
            if (File.Exists(pasta + "medir")) { var l = new int[4]; FantasianLimites(l); Escrever("[mem] objetos do kernel livres: semaforos " + l[0] + (l[1] < 0 ? " (erro " + l[1].ToString("x8") + ")" : "+") + ", mutexes " + l[2] + (l[3] < 0 ? " (erro " + l[3].ToString("x8") + ")" : "+")); }
            UnityEngine.SceneManagement.SceneManager.sceneLoaded += (c, m) => {
                Memoria("cena " + c.name + (Medindo ? ", varreduras " + Perfil.Limpezas() : ""), true);
                if (c.name == "TitleScene" && GameObject.Find("elenco") == null) { var te = Type.GetType("Fantasian.Teste.Elenco, Fantasian.Teste"); if (te != null) { var ge = new GameObject("elenco"); UnityEngine.Object.DontDestroyOnLoad(ge); ge.AddComponent(te); } else Escrever("Elenco ausente"); }
                if (c.name == "TitleScene" && File.Exists("ux0:data/FANTASIAN/teste.txt") && GameObject.Find("roteiro") == null) {
                    var tr = Type.GetType("Fantasian.Teste.Roteiro, Fantasian.Teste");
                    if (tr != null) { var gt = new GameObject("roteiro"); UnityEngine.Object.DontDestroyOnLoad(gt); gt.AddComponent(tr); }
                }
                if (c.name == "TitleScene" && File.Exists("ux0:data/FANTASIAN/video")) {
                    var go = new GameObject("video"); UnityEngine.Object.DontDestroyOnLoad(go); go.AddComponent<Fantasian.Video.VideoTeste>();
                }
            };
            UnityEngine.SceneManagement.SceneManager.sceneUnloaded += c => { cenasFora++; if (Medindo) Escrever("[limpa] saiu a cena " + c.name); };
            if (Medindo) Perfil.Ligar();
            var g = new GameObject("FantasianMemoria"); Object.DontDestroyOnLoad(g); g.AddComponent<Medidor>();
        }
        [DllImport("__Internal")] static extern void FantasianMemoria(uint[] saida);
        [DllImport("__Internal")] static extern void FantasianPrepararColetor(int divisor);
        [DllImport("__Internal")] static extern void FantasianLimites(int[] saida);
        [DllImport("__Internal")] static extern int FantasianVagas(); [DllImport("__Internal")] static extern int FantasianSombrasLigar();
        [DllImport("__Internal")] static extern uint FantasianMs();
        [DllImport("__Internal")] static extern void FantasianEscrever(string t);
        public static void Memoria(string onde, bool coletar = false) {
            var m = new uint[6]; FantasianMemoria(m); const uint K = 1024 * 1024;
            var t = "[mem] " + onde + ": livre main " + m[0] / K + " cdram " + m[1] / K + " phycont " + m[2] / K + " | libc " + m[3] / K + "/" + m[4] / K + " | gc " + m[5] / K + " MB, uso C# " + GC.GetTotalMemory(false) / K + " | gpu livre " + UnityEngine.PSVita.Diagnostics.GetFreeMemoryCDRAM() / (int)K + " | semaforos " + FantasianVagas();
            Escrever(t);
        }
        static int descargas; static float ultGc = -99f, ultDescarga = -99f; static AsyncOperation descarga; static int cenasFora, foraDesc = -1, foraGc = -1;
        static bool Folga(int mb) { return Livre() > mb; }
        /// Cada varredura de recursos e cada coleta param o jogo de 0,5 a 2 s no Vita, e uma troca de cena ou batalha pedia de 3 a 5 seguidas. Vale a primeira; as seguintes
        /// so rodam se uma cena saiu da memoria nesse meio tempo (ai ha o que liberar), se passaram 20 s ou se a memoria esta curta.
        public static void Coletar() {
            float t = Time.realtimeSinceStartup; bool pula = t - ultGc < 20f && foraGc == cenasFora && Folga(60); if (Medindo) Escrever("[limpa] coleta " + (pula ? "dispensada" : "feita") + ", cenas fora " + cenasFora);
            if (pula) return; ultGc = t; foraGc = cenasFora; GC.Collect(); Descarga();
        }
        public static AsyncOperation Descarregar() {
            float t = Time.realtimeSinceStartup; bool pula = descarga != null && (!descarga.isDone || t - ultDescarga < 20f && foraDesc == cenasFora && Folga(60)); if (Medindo) Escrever("[limpa] varredura " + (pula ? "dispensada" : "pedida") + ", cenas fora " + cenasFora);
            if (pula) return descarga; ultDescarga = t; foraDesc = cenasFora; return descarga = Resources.UnloadUnusedAssets();
        }
        /// Fim de AppDelegate.SystemGCCollect (o jogo chama antes e depois de UnloadUnusedAssets na troca de mapa).
        public static void Descarga() {
            if (medir < 1) return; descargas++; int nb = 0; foreach (var b in AssetBundle.GetAllLoadedAssetBundles()) nb++;
            Memoria("limpeza " + descargas + ", " + nb + " bundles, varreduras " + Perfil.Limpezas()); if (File.Exists("ux0:data/FANTASIAN/picar") && (descargas & 1) == 0) FantasianBlocos("ux0:data/FANTASIAN/limpo" + descargas + ".bin");
        }
        public static bool Medindo { get { if (medir == 0) medir = File.Exists("ux0:data/FANTASIAN/medir") ? 1 : -1; return medir > 0; } }
        static bool pico; static int medir; static long c0; static uint l0;
        public static void Marcar(string caminho) {
            if (medir == 0) medir = File.Exists("ux0:data/FANTASIAN/medir") ? 1 : -1;
            if (medir < 0) return;
            Despejar(); var m = new uint[6]; FantasianMemoria(m); long c = GC.GetTotalMemory(false);
            if (caminho[0] == '=' || c - c0 > 262144 || (long)l0 - m[0] > 262144) Escrever("[medir] +" + (c - c0) / 1024 + " KB C#, main livre " + m[0] / 1048576 + " (" + ((long)m[0] - l0) / 1024 + " KB) " + caminho);
            c0 = c; l0 = m[0]; if (!pico && m[0] < 14u << 20 && File.Exists("ux0:data/FANTASIAN/picar")) { pico = true; Escrever("[medir] pico em " + caminho); FantasianBlocos("ux0:data/FANTASIAN/pico.bin"); }
        }
        [DllImport("__Internal")] static extern void FantasianBlocos(string arquivo);
        public static void DespejarEm(string arquivo) { FantasianBlocos(arquivo); }
        public static void Despejar() {
            if (medir < 1 || !File.Exists("ux0:data/FANTASIAN/despejar")) return;
            GC.Collect(); File.Delete("ux0:data/FANTASIAN/despejar"); FantasianBlocos("ux0:data/FANTASIAN/memoria.bin");
        }
        /// Quanto as texturas carregadas ocupam na GPU, pelo formato e tamanho (o Profiler nao responde no player de console).
        public static void Tipos() {
            if (medir < 1) return;
            var l = new System.Collections.Generic.List<System.Collections.Generic.KeyValuePair<long, string>>(); long t2 = 0, rt = 0; int n2 = 0, nr = 0;
            foreach (var t in Resources.FindObjectsOfTypeAll<Texture>()) {
                long b; string q; var a = t as Texture2D; var r = t as RenderTexture;
                if (r != null) { if (!r.IsCreated()) continue; int bp = r.format == RenderTextureFormat.ARGBHalf ? 8 : r.format == RenderTextureFormat.R8 ? 1 : r.format == RenderTextureFormat.RGB565 || r.format == RenderTextureFormat.RHalf ? 2 : 4; b = (long)r.width * r.height * bp * Mathf.Max(1, r.antiAliasing) + (r.depth > 0 ? (long)r.width * r.height * 4 : 0); q = "RT " + r.format + " z" + r.depth + " aa" + r.antiAliasing; rt += b; nr++; }
                else if (a != null) { float bp = a.format == TextureFormat.DXT1 ? 0.5f : a.format == TextureFormat.DXT5 || a.format == TextureFormat.Alpha8 ? 1 : a.format == TextureFormat.RGB24 ? 3 : 4; b = (long)(a.width * a.height * bp * (a.mipmapCount > 1 ? 1.333f : 1)); q = a.format.ToString(); t2 += b; n2++; }
                else { b = (long)t.width * t.height * 6; q = t.GetType().Name; t2 += b; n2++; }
                l.Add(new System.Collections.Generic.KeyValuePair<long, string>(b, t.width + "x" + t.height + " " + q + " " + t.name));
            }
            l.Sort((x, y) => y.Key.CompareTo(x.Key)); Escrever("[gpu] " + n2 + " texturas " + t2 / 1048576 + " MB, " + nr + " RT " + rt / 1048576 + " MB");
            long mv = 0; int nm = 0, leg = 0; var lm = new System.Collections.Generic.List<System.Collections.Generic.KeyValuePair<long, string>>();
            foreach (var m in Resources.FindObjectsOfTypeAll<Mesh>()) { long b = UnityEngine.Profiling.Profiler.GetRuntimeMemorySizeLong(m); mv += b; nm++; if (m.isReadable) leg++; lm.Add(new System.Collections.Generic.KeyValuePair<long, string>(b, m.vertexCount + " vertices " + (m.isReadable ? "legivel " : "") + m.name)); }
            lm.Sort((x, y) => y.Key.CompareTo(x.Key)); Escrever("[gpu] " + nm + " malhas " + mv / 1024 + " KB, legiveis " + leg); for (int i = 0; i < lm.Count && i < 12; i++) Escrever("[gpu]   malha " + lm[i].Key / 1024 + " KB " + lm[i].Value);
            for (int i = 0; i < l.Count && i < 60; i++) Escrever("[gpu]  " + l[i].Key / 1024 + " KB " + l[i].Value);
        }
        public static void Linha(string t) { Escrever(t); }
        static readonly uint[] ml = new uint[6];
        public static uint Livre() { FantasianMemoria(ml); return ml[0] / 1048576; }
        static void Escrever(string t) { t = (FantasianMs() / 1000f).ToString("0.0") + " " + t; lock (trava) { if (saida != null) saida.WriteLine(t); FantasianEscrever(t); } }
        static void Gravar(string texto, string pilha, LogType tipo) {
            lock (trava) try {
                if (texto == ultima) { repetidas++; return; }
                if (repetidas > 0) Escrever("  (+" + repetidas + " iguais)");
                repetidas = 0; ultima = texto;
                Escrever("[" + tipo + "] " + texto);
                if (tipo == LogType.Exception || tipo == LogType.Error || tipo == LogType.Assert) Escrever(pilha);
            } catch (Exception) { }
        }
    }

    /// Ritmo dos quadros: 30 qps presos ao vsync (um quadro a cada dois), como no Switch; ux0:data/FANTASIAN/fps60 libera 60.
    public static class Ritmo {
        static int q;
        public static void Aplicar(int alvo, int vsync) {
            if (q == 0) q = File.Exists("ux0:data/FANTASIAN/fps60") ? 1 : 2;
            // Sem VSYNC (opcao do jogo) o quadro sai quando fica pronto, no maximo 30 por segundo; com VSYNC ele espera o proximo vblank.
            QualitySettings.vSyncCount = vsync == 0 ? 0 : q; Application.targetFrameRate = 60 / q;
        }
        // A 30 qps o passo de 0,02 s fazia a fisica rodar 2 ou 3 vezes por quadro; o jogo nao tem FixedUpdate de movimento.
        public static void Iniciar() { Aplicar(0, 1); Time.fixedDeltaTime = 1f / 30f; }
    }

    /// A cada 10 s: tempo de quadro medio e pior, quadros acima de 40 ms, coletas e lixo gerado. So escreve texto, entao fica sempre ligado.
    sealed class Medidor : MonoBehaviour {
        float quando, ultimo, ini, pior, fim; int vez, n, lentos, gc0; long mem, lixo; string cena = "";
        void Start() { ini = ultimo = Time.realtimeSinceStartup; fim = ini + 10f; gc0 = GC.CollectionCount(0); }
        void Update() {
            Fantasian.Compat.Arquivo.Aliviar(); Fantasian.Compat.Tela.Vigiar();
            float t = Time.realtimeSinceStartup, d = t - ultimo; ultimo = t; n++; if (d > pior) pior = d; if (d > 0.040f) lentos++;
            long m = GC.GetTotalMemory(false); if (m > mem) lixo += m - mem; mem = m;
            if (t >= fim) {
                int g = GC.CollectionCount(0);
                Registro.Linha("[ritmo] " + UnityEngine.SceneManagement.SceneManager.GetActiveScene().name + ": media " + ((t - ini) * 1000f / n).ToString("0.0") + " ms, pior " + (pior * 1000f).ToString("0") + " ms, " + lentos + " de " + n + " acima de 40 ms, coletas " + (g - gc0) + ", lixo " + (lixo / 1024f / n).ToString("0.0") + " KB/quadro");
                Perfil.Relatar(n); Fantasian.Compat.MedeUI.Relatar(); gc0 = g; ini = t; fim = t + 10f; n = lentos = 0; pior = 0; lixo = 0;
            }
            if (t < quando) return; quando = t + 20f; Registro.Memoria("quadro " + Time.frameCount);
        }
    }

    /// O jogo troca a fonte da versao quando o idioma muda; a assinatura acompanha.
    public sealed class MesmaFonte : MonoBehaviour {
        public Text origem; Text meu;
        void Awake() { meu = GetComponent<Text>(); }
        void LateUpdate() { if (origem != null && meu.font != origem.font) meu.font = origem.font; }
    }
}
