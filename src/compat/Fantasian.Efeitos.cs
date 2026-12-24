// Efeitos sonoros sob demanda. O jogo precarrega categorias inteiras (campo: 809, batalha: 1.018 clipes, ~55 MB no Vita).
// Aqui o clipe entra na primeira vez que toca e fica num cache; o AssetBundle dele e fechado em seguida.
using System.Collections.Generic;
using UnityEngine;

namespace Fantasian.Compat {
    /// Pontos que o jogo chama para os modelos dos personagens (Fantasian.Elenco.cs).
    public static class Elenco {
        static readonly string[] nada = new string[0]; public static System.Action<string, string> Mudanca;
        public static string[] Nenhum() { return nada; }
        public static void VaiMudar(string id, string sub) { if (Mudanca != null) Mudanca(id, sub); }
        public static void Faltou(string caminho) { Debug.LogWarning("[elenco] carregado na hora: " + caminho); }
    }

    /// Imagem dos opacos para os efeitos de refracao (mar, rio, cristal, gelo, luzes). No PC ela vem do GrabPass da nevoa; aqui a nevoa le o
    /// proprio pixel (gxm/pixel_atual.py) e a copia e feita uma vez por quadro pela GPU, junto da profundidade combinada.
    /// Imagens fora de potencia de 2 foram redimensionadas na conversao (conv/texturas.py, pot) e o retangulo da textura ficou em outra escala que o do Sprite;
    /// a margem calculada pela engine misturava as duas e o desenho saia achatado (ilustracao do menu de equipamento). UnityEngine.UI chama isto no lugar de DataUtility.GetPadding.
    public static class Imagem {
        static int Pot(float n) { float alvo = n * 0.75f; int p = 4; while (p < alvo * 0.85f) p *= 2; return Mathf.Min(p, 2048); }
        public static Vector4 Margem(Sprite s) {
            var m = UnityEngine.Sprites.DataUtility.GetPadding(s); if (s.packed) return m;
            var r = s.rect; int w = (int)r.width, h = (int)r.height; if ((w & (w - 1)) == 0 && (h & (h - 1)) == 0) return m;
            var t = s.texture; if (t == null || t.width == w && t.height == h || t.width != Pot(w) || t.height != Pot(h)) return m;
            var q = s.textureRect; m.z = Mathf.Max(0f, r.width - m.x - q.width * r.width / t.width); m.w = Mathf.Max(0f, r.height - m.y - q.height * r.height / t.height); return m;
        }
    }

    public static class Tela {
        static RenderTexture copia; static GameObject efeitos; static float quando;
        /// O jogo copia a tela na fila 2501 (Quad_AfterOpaque) e de novo na 3999 (Quad_BeforeOverlay, quando ha particulas). Na 2018.2 quem nao tem GrabPass proprio recebe a ultima
        /// captura do quadro, com a agua dentro: o rio se realimentava e clareava a cada golpe (GolemHill, 24/12/2026). A agua passa a ter a copia certa presa ao material.
        static bool Agua(Shader s) { var n = s.name; return n == "Fantasian/River" || n == "Fantasian/MagicRiver" || n.StartsWith("Fantasian/Ocean") || n == "LuxWater/Fanta_WaterSurface"; }
        static void Prender(MeshRenderer[] l) { if (copia != null) foreach (var r in l) { var m = r.sharedMaterial; if (m != null && Agua(m.shader)) m.SetTexture("_GrabTexture", copia); } }
        /// O cenario da batalha entra depois: procura o MapEffects novo uma vez por segundo.
        /// A copia so interessa a agua, vidro, cristal e distorcoes. Sem nenhum deles na tela ha 60 quadros, basta renovar a cada 4 quadros (se um aparecer, comeca com um fundo de no maximo 4 quadros atras).
        const string Marca = "FantasianDepoisDosOpacos"; static UnityEngine.Rendering.CommandBuffer copiar; static Camera camera; static bool ligada;
        [System.Runtime.InteropServices.DllImport("__Internal")] static extern int FantasianCaptura();
        const UnityEngine.Rendering.CameraEvent Quando = UnityEngine.Rendering.CameraEvent.AfterForwardOpaque;
        static void Desligar() { if (ligada && camera != null) camera.RemoveCommandBuffer(Quando, copiar); ligada = false; camera = null; if (copiar != null) copiar.Release(); copiar = null; }
        static void Quadro() {
            if (copiar == null) return;
            if (camera == null) { ligada = false; foreach (var c in Camera.allCameras) if (c.commandBufferCount > 0) foreach (var b in c.GetCommandBuffers(Quando)) if (b.name == Marca) camera = c; if (camera == null) return; }
            bool quer = FantasianCaptura() < 60 || (Time.frameCount & 3) == 0; if (quer == ligada) return; ligada = quer;
            if (quer) camera.AddCommandBuffer(Quando, copiar); else camera.RemoveCommandBuffer(Quando, copiar);
        }
        public static void Vigiar() { if (copia != null) Quadro(); if (copia == null || Time.unscaledTime < quando) return; quando = Time.unscaledTime + 1f; var g = GameObject.Find("MapEffects"); if (g == efeitos) return; efeitos = g; if (g != null) Prender(g.transform.root.GetComponentsInChildren<MeshRenderer>(true)); }
        /// Pos-efeito em pausa (entrada da batalha): a tela fica na cor de fundo da camera, como quando a engine limpava a imagem intermediaria.
        public static void Vazia(Component x) { var c = x.GetComponent<Camera>(); GL.Clear(true, true, c.backgroundColor); }
        public static void Copiar(UnityEngine.Rendering.CommandBuffer cb, RenderTexture cor) {
            if (cor == null) return;
            // a camera do pos-efeito nao desenha nada: a engine limpava (e gravava) uma tela inteira de cor e profundidade que PostEffectLayer.OnRenderImage ignora
            foreach (var c in Camera.allCameras) if (c.clearFlags != CameraClearFlags.Nothing && c.GetComponent("PostEffectLayer") != null) { Fantasian.Port.Registro.Linha("[gpu] camera " + c.name + " mascara " + c.cullingMask.ToString("x") + " limpeza " + c.clearFlags + " -> nenhuma, hdr " + c.allowHDR + " msaa " + c.allowMSAA + " rt " + c.forceIntoRenderTexture + " caminho " + c.actualRenderingPath + " alvo " + c.targetTexture + " com " + string.Join(",", System.Array.ConvertAll(c.GetComponents<Component>(), x => x.GetType().Name))); c.clearFlags = CameraClearFlags.Nothing; c.allowHDR = c.allowMSAA = false; c.forceIntoRenderTexture = false; }
            if (copia == null || copia.width != cor.width || copia.height != cor.height) { if (copia != null) copia.Release(); copia = new RenderTexture(cor.width, cor.height, 0, cor.format) { name = "CopiaDaTela", useMipMap = false, wrapMode = TextureWrapMode.Clamp }; copia.Create(); efeitos = null; }
            cb.SetGlobalTexture("_GrabTexture", copia); Desligar(); cb.name = Marca; copiar = new UnityEngine.Rendering.CommandBuffer { name = "Copia da tela" }; copiar.Blit((Texture)cor, copia);
            // o jogo faz esta mesma copia, no mesmo ponto (fila 2501), com um quadrado de GrabPass; as duas juntas custavam 2 MB e mais uma quebra de cena por quadro
            var l = Resources.FindObjectsOfTypeAll<MeshRenderer>(); Prender(l);
            foreach (var r in l) if (r.name == "Quad_AfterOpaque" && r.enabled && r.gameObject.scene.IsValid()) for (var x = r.transform; x != null; x = x.parent) if (x.name == "FieldCameraSwitcher") { r.enabled = false; break; }
        }
    }

    /// O jogo da uma copia do AnimatorOverrideController a cada personagem (uns 2 MB de tabelas na engine para 149 animacoes) porque
    /// alguns roteiros trocam animacoes. Aqui todos usam o original e a copia so nasce na primeira troca daquele personagem.
    /// Trocar o controlador por uma copia do mesmo AnimatorController nao reinicia a maquina de estados (documentacao da Unity).
    public static class Animacao {
        static readonly HashSet<int> proprios = new HashSet<int>();
        static readonly Dictionary<int, AnimatorOverrideController> comuns = new Dictionary<int, AnimatorOverrideController>();
        public static AnimatorOverrideController Mesmo(AnimatorOverrideController c) { return c; }
        public static AnimatorOverrideController Novo(RuntimeAnimatorController c) {
            AnimatorOverrideController r; int k = c.GetInstanceID(); if (comuns.TryGetValue(k, out r) && r != null) return r;
            return comuns[k] = new AnimatorOverrideController(c);
        }
        public static AnimatorOverrideController Proprio(AnimatorOverrideController c) {
            if (c == null || proprios.Contains(c.GetInstanceID())) return c;
            var r = UnityEngine.Object.Instantiate(c); proprios.Add(r.GetInstanceID()); return r;
        }
        public static void Soltar(UnityEngine.Object c) { if (c != null && proprios.Remove(c.GetInstanceID())) UnityEngine.Object.Destroy(c); }
    }

    public static class Efeitos {
        public static bool Pendente;    // algum som ainda carregando: sem isso SoundCache.Update percorria ~2.000 itens todo quadro
        const int Limite = 160;             // ~4 MB de HEVAG/OGG em media
        sealed class Item { public AudioClip Clipe; public int Uso; }
        static readonly Dictionary<string, Item> cache = new Dictionary<string, Item>(); static int relogio;
        /// Categorias carregadas em massa: campo (2), batalha (3) e as falas de batalha (VO_BT_*, VOEN_BT_*: ~1.150 clipes de categoria 0).
        public static bool SobDemanda(int categoria, string id) { return categoria >= 2 || id.IndexOf("_BT_", System.StringComparison.OrdinalIgnoreCase) >= 0; }
        public static AudioClip Pegar(string bundle) {
            Item i; relogio++;
            if (cache.TryGetValue(bundle, out i) && i.Clipe != null) { i.Uso = relogio; return i.Clipe; }
            var ab = Arquivo.Carregar(bundle); if (ab == null) return null;
            var nomes = ab.GetAllAssetNames(); var c = nomes.Length > 0 ? ab.LoadAsset<AudioClip>(nomes[0]) : null; ab.Unload(false);
            if (c == null) return null;
            if (cache.Count >= Limite) Aliviar();
            cache[bundle] = new Item { Clipe = c, Uso = relogio }; return c;
        }
        // Solta a metade menos usada, menos o que estiver em alguma fonte de som.
        static void Aliviar() {
            var usados = new HashSet<AudioClip>(); foreach (var f in Object.FindObjectsOfType<AudioSource>()) if (f.clip != null) usados.Add(f.clip);
            var l = new List<KeyValuePair<string, Item>>(cache); l.Sort((a, b) => a.Value.Uso.CompareTo(b.Value.Uso));
            for (int k = 0; k < l.Count / 2; k++) { var c = l[k].Value.Clipe; if (c != null && usados.Contains(c)) continue; cache.Remove(l[k].Key); if (c != null) Resources.UnloadAsset(c); }
        }
    }
}

namespace Fantasian.Compat {
    /// So com INSTRUI=1 no refaz.sh: quanto custa refazer cada elemento da interface.
    public static class MedeUI {
        static readonly System.Collections.Generic.Dictionary<string, float[]> t = new System.Collections.Generic.Dictionary<string, float[]>(); static float fim;
        public static void Rebuild(UnityEngine.UI.ICanvasElement e, UnityEngine.UI.CanvasUpdate u) {
            float a = UnityEngine.Time.realtimeSinceStartup; Oculta.Rebuild(e, u); a = UnityEngine.Time.realtimeSinceStartup - a; string n = "?"; try { var x = e.transform; n = u + " " + e.GetType().Name + " " + x.name; for (int i = 0; i < 5 && x.parent != null; i++) { x = x.parent; n += "<" + x.name; } } catch (System.Exception) { }
            float[] v; if (!t.TryGetValue(n, out v)) t[n] = v = new float[2]; v[0] += a; v[1]++;
        }
        public static void Relatar() { float s = 0; int c = 0; foreach (var k in t) { s += k.Value[0]; c += (int)k.Value[1]; } if (s < 0.2f) { t.Clear(); return; } var l = new System.Collections.Generic.List<System.Collections.Generic.KeyValuePair<string, float[]>>(t); l.Sort((a, b) => b.Value[0].CompareTo(a.Value[0]));
            Fantasian.Port.Registro.Linha("[ui] " + (s * 1000).ToString("0") + " ms em " + c); for (int i = 0; i < 22 && i < l.Count; i++) Fantasian.Port.Registro.Linha("[ui]   " + (l[i].Value[0] * 1000).ToString("0") + " ms x" + l[i].Value[1] + " " + l[i].Key); t.Clear(); }
    }
}

namespace Fantasian.Compat {
    using System.Collections.Generic; using UnityEngine; using UnityEngine.UI;
    /// Interface escondida nao gera malha. O jogo mantem ligados todos os menus (~1700 elementos no campo), invisiveis por CanvasGroup com alfa 0 e sem receber toque: cada texto e imagem
    /// era montado na carga do campo e os que tem animacao em laco, a cada quadro. Aqui eles ficam na espera, agrupados pelo CanvasGroup que os esconde, e entram na fila normal no mesmo
    /// quadro em que o grupo aparece. O layout nao muda. Chamado por CanvasUpdateRegistry.PerformUpdate (PatchMotor.cs).
    public static class Oculta {
        sealed class PorReferencia<T> : IEqualityComparer<T> where T : class { public bool Equals(T a, T b) { return ReferenceEquals(a, b); } public int GetHashCode(T a) { return System.Runtime.CompilerServices.RuntimeHelpers.GetHashCode(a); } }
        static readonly Dictionary<CanvasGroup, List<Graphic>> espera = new Dictionary<CanvasGroup, List<Graphic>>(new PorReferencia<CanvasGroup>()); static readonly Dictionary<Graphic, CanvasGroup> de = new Dictionary<Graphic, CanvasGroup>(new PorReferencia<Graphic>());
        static readonly List<CanvasGroup> saem = new List<CanvasGroup>();
        static bool Esconde(CanvasGroup c) { return c != null && c.alpha <= 0f && !c.blocksRaycasts; }
        public static int Total { get { return de.Count; } }
        public static void Antes() {
            if (espera.Count == 0) return; saem.Clear();
            foreach (var k in espera) if (!Esconde(k.Key)) saem.Add(k.Key);
            for (int i = 0; i < saem.Count; i++) { var l = espera[saem[i]]; espera.Remove(saem[i]); for (int j = 0; j < l.Count; j++) { var g = l[j]; CanvasGroup c; if (!de.TryGetValue(g, out c) || !ReferenceEquals(c, saem[i])) continue; de.Remove(g); if (g != null && g.IsActive()) CanvasUpdateRegistry.RegisterCanvasElementForGraphicRebuild(g); } }
        }
        /// Listas (ScrollRect) e recortes (RectMask2D) de telas fechadas nao precisam se medir a cada quadro. A lista de CanvasGroup acima de cada um e refeita a cada ~2 s.
        sealed class Grupos { public int Quando; public CanvasGroup[] L; }
        static readonly Dictionary<Component, Grupos> grupos = new Dictionary<Component, Grupos>(new PorReferencia<Component>()); static readonly List<CanvasGroup> tmp = new List<CanvasGroup>();
        public static bool Quieta(Component x) {
            Grupos g; int f = Time.frameCount;
            if (!grupos.TryGetValue(x, out g)) { if (grupos.Count > 600) grupos.Clear(); grupos[x] = g = new Grupos { Quando = -999 }; }
            if (f - g.Quando > 60) {
                tmp.Clear(); for (var t = x.transform; t != null; t = t.parent) { var c = t.GetComponent<CanvasGroup>(); if (c == null) continue; tmp.Add(c); if (c.ignoreParentGroups) break; }
                g.L = tmp.ToArray(); g.Quando = f + (grupos.Count & 31);
            }
            for (int i = 0; i < g.L.Length; i++) if (Esconde(g.L[i])) return true;
            return false;
        }
        static readonly sbyte[] formatos = new sbyte[64];
        public static bool Suporta(RenderTextureFormat f) { int i = (int)f; if (i < 0 || i >= 64) return SystemInfo.SupportsRenderTextureFormat(f); if (formatos[i] == 0) formatos[i] = (sbyte)(SystemInfo.SupportsRenderTextureFormat(f) ? 1 : -1); return formatos[i] > 0; }
        static bool Adia(Graphic g) {
            CanvasGroup c; var t = g.transform;
            if (de.TryGetValue(g, out c)) { if (Esconde(c) && t.IsChildOf(c.transform)) return true; de.Remove(g); }
            for (; t != null; t = t.parent) { c = t.GetComponent<CanvasGroup>(); if (c == null) continue; if (Esconde(c)) break; if (c.ignoreParentGroups) return false; }
            if (t == null) return false;
            List<Graphic> l; if (!espera.TryGetValue(c, out l)) espera[c] = l = new List<Graphic>(); l.Add(g); de[g] = c; return true;
        }
        public static void Rebuild(ICanvasElement e, CanvasUpdate u) { if (u == CanvasUpdate.PreRender) { var g = e as Graphic; if (g != null && Adia(g)) return; } e.Rebuild(u); }
    }
}
