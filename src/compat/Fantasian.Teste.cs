// Roteiro de testes: percorre cenarios, mapas e batalhas sem ninguem no controle e registra memoria, tempo e erros de cada um.
// So age quando existe ux0:data/FANTASIAN/teste.txt; uma ordem por linha:
//   cenario <id>            entra no jogo no ponto da historia (tabela de cenarios do proprio jogo; "novo" = jogo novo)
//   mapa <id> <sub>         muda de mapa                mapas [filtro]      todos os mapas de campo
//   batalha <id>            inicia a batalha            batalhas [passo]    uma batalha a cada <passo> da tabela
//   auto <0|1>              aperta X sozinho            espera <s>  foto <nome>  tecla <bit> [s]  listar  sair
// O texto "[teste] foto <nome>" no log marca a hora da captura para quem roda no emulador.
using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Reflection;
using UnityEngine;

namespace Fantasian.Teste {
    public sealed class Roteiro : MonoBehaviour {
        const BindingFlags Tudo = BindingFlags.Instance | BindingFlags.Static | BindingFlags.Public | BindingFlags.NonPublic;
        bool auto; float proximo; int erros; string ultimoErro = "";
        static void Diz(string t) { Fantasian.Port.Registro.Linha("[teste] " + t); }
        void OnEnable() { Application.logMessageReceived += Ouve; }
        void OnDisable() { Application.logMessageReceived -= Ouve; }
        void Ouve(string m, string p, LogType t) { if (t == LogType.Exception || t == LogType.Error) { erros++; ultimoErro = m.Length > 160 ? m.Substring(0, 160) : m; } }
        void Update() {
            if (!auto) return;
            float t = Time.unscaledTime; if (t > proximo) proximo = t + 0.7f;
            Rewired.Injetor.Botoes = proximo - t < 0.12f ? 1u : 0u;
        }
        void Esconder(Camera c) {
            if (sem != null) foreach (var r in Resources.FindObjectsOfTypeAll<Renderer>()) if (r.enabled && r.gameObject.scene.IsValid()) foreach (var m in r.sharedMaterials) if (m != null && m.shader != null) { var ns = m.shader.name; if (vistosS.Add(ns)) Diz("shader " + ns + " em " + r.name); foreach (var q in sem) if (q.Length > 0 && ns.Contains(q)) r.enabled = false; }
        }
        string[] sem; readonly HashSet<string> vistosS = new HashSet<string>();
        static string Mem() { return Fantasian.Port.Registro.Livre() + " MB livres"; }
        static FieldManager Campo { get { return FieldManager.EnableInstance ? FieldManager.Instance : null; } }

        IEnumerator Start() {
            yield return new WaitForSecondsRealtime(6f);
            foreach (var l0 in File.ReadAllLines("ux0:data/FANTASIAN/teste.txt")) {
                var l = l0.Trim(); if (l.Length == 0 || l[0] == '#') continue;
                var a = l.Split(new[] { ' ' }, StringSplitOptions.RemoveEmptyEntries); Diz("> " + l);
                switch (a[0]) {
                    case "auto": auto = a[1] == "1"; if (!auto) Rewired.Injetor.Botoes = 0; break;
                    case "espera": yield return new WaitForSecondsRealtime(float.Parse(a[1])); break;
                    case "foto": yield return Foto(a[1]); break;
                    case "tecla": Rewired.Injetor.Botoes = 1u << int.Parse(a[1]); yield return new WaitForSecondsRealtime(a.Length > 2 ? float.Parse(a[2]) : 0.15f); Rewired.Injetor.Botoes = 0; yield return new WaitForSecondsRealtime(0.3f); break;
                    case "listar": Listar(); break; case "interface": Interface(); break;
                    case "cenario": yield return Cenario(a[1]); break;
                    case "mapa": yield return Mapa(a[1], a.Length > 2 ? a[2] : ""); break;
                    case "mapas":
                        foreach (var m in DatabaseManager.Instance.mapInfoTable.items.Where(x => x.mapType == MapType.Field && (a.Length < 2 || x.id.Contains(a[1]))).ToArray()) yield return Mapa(m.id, m.subId);
                        break;
                    case "batalha": yield return Batalha(a[1]); break;
                    case "filma": if (a.Length > 4) Rewired.Injetor.Eixo = new Vector2(float.Parse(a[3]), float.Parse(a[4])); yield return Filma(a[1], float.Parse(a[2]), -1); Rewired.Injetor.Eixo = Vector2.zero; break;
                    case "corte": yield return Corte(a[1], a.Length > 2 ? float.Parse(a[2]) : 200f, a.Length > 3 ? int.Parse(a[3]) : 0, a.Length > 4 && a[4] == "1"); break;
                    case "passeia": yield return Passeia(a[1], float.Parse(a[2]), a.Length > 3 ? int.Parse(a[3]) : 1); break;
                    case "filmab": yield return FilmaBatalha(a[1], float.Parse(a[2])); break;
                    case "luta": yield return Luta(a[1]); break;
                    case "batalhas": { var b = DatabaseManager.Instance.battleMasterInfoTable.items; int passo = a.Length > 1 ? int.Parse(a[1]) : 1; for (int i = 0; i < b.Length; i += passo) yield return Batalha(b[i].id); } break;
                    case "verificar": yield return Verificar(); break;
                    case "despejar": GC.Collect(); Fantasian.Port.Registro.DespejarEm("ux0:data/FANTASIAN/" + a[1] + ".bin"); Diz("despejou " + a[1]); break;
                    case "clonar": yield return Clonar(a[1], int.Parse(a[2])); break;
                    case "sem": sem = l.Substring(4).Split('|'); Camera.onPreCull += Esconder; break;
                    case "quem": Quem(a.Length > 1 ? a[1] : ""); break;
                    case "relata": relata = float.Parse(a[1]); break;
                    case "visao": Visao(); break;
                    case "le": Le(a); break;
                    case "escala": typeof(ScreenMonitor).GetMethod("UpdateRenderingSize", BindingFlags.Static | BindingFlags.Public | BindingFlags.NonPublic).Invoke(null, new object[] { float.Parse(a[1]) }); break;
                    case "mip": QualitySettings.masterTextureLimit = int.Parse(a[1]); break;
                    case "pontos": foreach (var q in Campo.CurrentField.startPoints) Diz("ponto " + q.name + " " + q.transform.position); break;
                    case "ponto": { int np = int.Parse(a[1]); var lp = Campo.CurrentField.startPoints; if (np < lp.Count) { Campo.fieldPlayer.transform.position = lp[np].transform.position; Diz("em " + lp[np].name); } yield return new WaitForSecondsRealtime(2.5f); } break;
                    case "nomes": File.WriteAllLines("ux0:data/FANTASIAN/" + a[1] + ".txt", AssetBundle.GetAllLoadedAssetBundles().Select(x => x.name).ToArray()); break;
                    case "bundles": yield return Abertos(a.Length > 1 ? a[1] : ""); break;
                    case "gpu": Fantasian.Port.Registro.Tipos(); break;
                    case "rend": Rend(a[1]); break;
                    case "ajusta": Ajusta(a); break;
                    case "sair": Diz("fim"); Application.Quit(); break;
                }
            }
            Diz("fim do roteiro");
        }
        /// Abre e fecha cada bundle (menos sons) para achar os que a engine recusa.
        IEnumerator Verificar() {
            int n = 0, r = 0; var pronto = new HashSet<string>(AssetBundle.GetAllLoadedAssetBundles().Select(x => x.name));
            foreach (var nome in Fantasian.Compat.Pacotes.Todos()) {
                if (nome.StartsWith("wav/") || nome.StartsWith("txt/")) continue; if (!Fantasian.Compat.Arquivo.Existe(nome)) continue;
                erros = 0; ultimoErro = ""; var ab = Fantasian.Compat.Arquivo.Carregar(Application.streamingAssetsPath + "/StandaloneWindows64/packA/" + nome); n++;
                if (ab == null) { if (!ultimoErro.Contains("already loaded")) { r++; Diz("RECUSADO " + nome); } } else ab.Unload(true);
                if (n % 50 == 0) { yield return null; if (n % 1000 == 0) Diz(n + " abertos, " + r + " recusados, " + Mem()); }
            }
            Diz("verificados " + n + ", recusados " + r);
        }
        IEnumerable<Material> Mats(string sh) { var v = new HashSet<Material>(); foreach (var r in Resources.FindObjectsOfTypeAll<Renderer>()) if (r.gameObject.scene.IsValid() && r.gameObject.activeInHierarchy) foreach (var m in r.sharedMaterials) if (m != null && m.shader != null && m.shader.name.Contains(sh)) v.Add(m); return v; }
        /// le <parte do nome do shader | global> prop...: valores que o programa recebe
        void Le(string[] a) {
            if (a[1] == "global") { for (int i = 2; i < a.Length; i++) { var t = Shader.GetGlobalTexture(a[i]); Diz("global " + a[i] + " = " + Shader.GetGlobalVector(a[i]).ToString("G5") + " num " + Shader.GetGlobalFloat(a[i]) + (t == null ? "" : " tex " + t.name + " " + t.width + "x" + t.height)); } return; }
            foreach (var m in Mats(a[1])) { Diz("material " + m.name + " " + m.shader.name + " [" + string.Join(" ", m.shaderKeywords) + "] suportado " + m.shader.isSupported);
                for (int i = 2; i < a.Length; i++) if (!m.HasProperty(a[i])) Diz("  sem " + a[i]); else { Texture t = null; try { t = m.GetTexture(a[i]); } catch (Exception) { } Diz("  " + a[i] + " = " + m.GetVector(a[i]).ToString("G5") + " num " + m.GetFloat(a[i]) + (t == null ? "" : " tex " + t.name + " " + t.width + "x" + t.height + " " + (t is Texture2D ? ((Texture2D)t).format.ToString() : ""))); } }
        }
        /// bundles [prefixo]: quantos estao abertos por pasta; com prefixo, solta (Unload(false)) os da pasta e mede quanto volta
        IEnumerator Abertos(string p) {
            var t = AssetBundle.GetAllLoadedAssetBundles().ToArray(); foreach (var g in t.GroupBy(x => { var n = x.name; int i = n.IndexOf('/'); int j = n.IndexOf('_', i + 1); int k = j < 0 ? -1 : n.IndexOf('_', j + 1); return n.Substring(0, i < 0 ? 0 : i) + " " + (j < 0 ? n : n.Substring(j + 1, Math.Min(5, n.Length - j - 1))); }).OrderByDescending(g => g.Count()).Take(40)) Diz("bundles " + g.Key + " " + g.Count());
            Diz("bundles total " + t.Length + ", " + Mem()); if (p == "") yield break;
            yield return null; GC.Collect(); uint l = Fantasian.Port.Registro.Livre(); int n0 = 0; foreach (var b in t) if (b.name.StartsWith(p)) { b.Unload(false); n0++; }
            yield return new WaitForSecondsRealtime(1f); Diz("soltou " + n0 + " de " + p + ": " + l + " -> " + Mem());
        }
        /// rend <parte do nome do objeto, material ou shader>: por que algo nao aparece
        void Rend(string q) { foreach (var r in Resources.FindObjectsOfTypeAll<Renderer>()) { if (!r.gameObject.scene.IsValid()) continue; var m = r.sharedMaterial; var sh = m == null ? "-" : m.name + " " + (m.shader == null ? "-" : m.shader.name + " sup " + m.shader.isSupported + " passes " + m.passCount + " fila " + m.renderQueue);
            if (!(r.name + " " + sh).Contains(q)) continue; var f = r.GetComponent<MeshFilter>(); var e = f == null ? null : f.sharedMesh; var pai = ""; for (var x = r.transform; x != null; x = x.parent) pai = x.name + (x.gameObject.activeSelf ? "" : "(x)") + "/" + pai;
            Diz("rend " + pai + " ligado " + r.enabled + " ativo " + r.gameObject.activeInHierarchy + " visivel " + r.isVisible + " camada " + r.gameObject.layer + " " + r.bounds.center + r.bounds.size + " malha " + (e == null ? "-" : e.name + " " + e.vertexCount) + " | " + sh); } }
        /// ajusta <shader> <prop> <n> | <x y z w>
        void Ajusta(string[] a) { foreach (var m in Mats(a[1])) if (a.Length == 4) m.SetFloat(a[2], float.Parse(a[3])); else m.SetVector(a[2], new Vector4(float.Parse(a[3]), float.Parse(a[4]), float.Parse(a[5]), float.Parse(a[6]))); }
        void Visao() {
            foreach (var c in Resources.FindObjectsOfTypeAll<Camera>()) if (c.gameObject.scene.IsValid()) Diz("camera " + c.transform.root.name + "/" + c.name + " ativa " + c.isActiveAndEnabled + " prof " + c.depth + " pos " + c.transform.position + " rot " + c.transform.eulerAngles + " fov " + c.fieldOfView + " mascara " + c.cullingMask.ToString("x") + " alvo " + (c.targetTexture == null ? "-" : c.targetTexture.name) + " perto/longe " + c.nearClipPlane + "/" + c.farClipPlane);
            foreach (var c in Resources.FindObjectsOfTypeAll<Camera>()) if (c.gameObject.scene.IsValid() && c.isActiveAndEnabled) {
                foreach (var b in c.GetComponents<MonoBehaviour>()) { if (b == null) continue; Diz("comp " + c.name + " " + b.GetType().FullName + " " + b.enabled);
                    foreach (var y in b.GetType().GetFields(Tudo)) { try { if (y.IsStatic) continue; var v = y.GetValue(b); if (v == null) continue; var ty = v.GetType(); if (ty.IsPrimitive || ty.IsEnum || v is string || v is Color || v is Vector4 || v is Vector3 || v is Vector2 || v is UnityEngine.Object) Diz("   " + y.Name + " = " + v); else Diz("   " + y.Name + " : " + JsonUtility.ToJson(v)); } catch (Exception) { } } }
                foreach (UnityEngine.Rendering.CameraEvent ev in Enum.GetValues(typeof(UnityEngine.Rendering.CameraEvent))) foreach (var cb in c.GetCommandBuffers(ev)) Diz("cmd " + c.name + " " + ev + " " + cb.name + " " + cb.sizeInBytes);
            }
            var f = Campo; if (f != null) foreach (var x in typeof(FieldManager).GetProperties(Tudo)) { try { if (x.GetIndexParameters().Length == 0 && (x.Name.Contains("amera") || x.Name.Contains("layer") || x.Name.Contains("tartPoint"))) { var v = x.GetValue(f, null); Diz("campo." + x.Name + " = " + v + (v is Component ? " " + ((Component)v).transform.position : "")); } } catch (Exception) { } }
            int n = 0; foreach (var r in Resources.FindObjectsOfTypeAll<Renderer>()) {
                if (!r.gameObject.scene.IsValid() || !r.gameObject.activeInHierarchy || !r.enabled) continue; n++;
                if (!r.isVisible && !r.name.Contains("roj") && !(r.sharedMaterial != null && r.sharedMaterial.shader != null && r.sharedMaterial.shader.name.Contains("roj"))) continue;
                var m = r.sharedMaterial; Diz("desenho " + (r.isVisible ? "V " : "- ") + r.transform.root.name + "/" + r.name + " camada " + r.gameObject.layer + " centro " + r.bounds.center + " tam " + r.bounds.size + " " + (m == null ? "sem material" : m.shader.name + " fila " + m.renderQueue + " tex " + (m.HasProperty("_MainTex") && m.mainTexture != null ? m.mainTexture.name : "-")));
            }
            Diz("ligados " + n);
        }
        /// Quanto custa cada copia de um personagem ja carregado.
        IEnumerator Clonar(string nome, int n) {
            var an = Resources.FindObjectsOfTypeAll<Animator>().Where(x => x.gameObject.scene.IsValid() && x.gameObject.activeInHierarchy).ToArray();
            foreach (var x in an) Diz("animator " + x.transform.root.name + "/" + x.name + " " + (x.runtimeAnimatorController == null ? "-" : x.runtimeAnimatorController.GetType().Name + " " + x.runtimeAnimatorController.name + " " + x.runtimeAnimatorController.animationClips.Length));
            var o = an.FirstOrDefault(x => x.name.Contains(nome)); if (o == null) { Diz("sem " + nome); yield break; }
            GC.Collect(); Fantasian.Port.Registro.DespejarEm("ux0:data/FANTASIAN/antes.bin"); uint l = Fantasian.Port.Registro.Livre();
            var v = new List<GameObject>(); for (int i = 0; i < n; i++) { v.Add(Instantiate(o.gameObject)); yield return null; }
            yield return new WaitForSecondsRealtime(2f); GC.Collect(); Fantasian.Port.Registro.DespejarEm("ux0:data/FANTASIAN/depois.bin");
            Diz("clonou " + n + "x " + o.name + ": " + l + " -> " + Fantasian.Port.Registro.Livre() + " MB livres");
        }
        IEnumerator Foto(string n) { yield return new WaitForEndOfFrame(); Diz("foto " + n); yield return new WaitForSecondsRealtime(1.5f); }
        static string Trilha(Transform x) { var r = x.name; int i = 0; for (x = x.parent; x != null && i < 7; x = x.parent, i++) r += "<" + x.name; return r; }
        /// interface: o que esta ativo (Canvas, Animators, grupos invisiveis) e quantos componentes com Update/LateUpdate rodam por quadro
        void Interface() {
            foreach (var c in Resources.FindObjectsOfTypeAll<Canvas>()) if (c.isActiveAndEnabled && c.gameObject.scene.IsValid()) { int g = 0, v = 0; foreach (var q in c.GetComponentsInChildren<UnityEngine.UI.Graphic>()) { g++; if (q.canvasRenderer.GetAlpha() < 0.004f || q.canvasRenderer.cull) v++; }
                Diz("canvas " + c.renderMode + " raiz " + c.isRootCanvas + " ordem " + c.sortingOrder + " graficos " + g + " invisiveis " + v + " " + Trilha(c.transform)); }
            foreach (var a in Resources.FindObjectsOfTypeAll<Animator>()) if (a.isActiveAndEnabled && a.gameObject.scene.IsValid()) { var cl = ""; try { foreach (var i in a.GetCurrentAnimatorClipInfo(0)) cl += i.clip.name + (i.clip.isLooping ? "(laco) " : " "); } catch (Exception) { } var gr = a.GetComponentInParent<CanvasGroup>(); float al = 1; for (var x = a.transform; x != null; x = x.parent) { var cg = x.GetComponent<CanvasGroup>(); if (cg != null) al *= cg.alpha; }
                Diz("animator " + (a.GetComponentInParent<Canvas>() == null ? "3d " : "ui ") + a.cullingMode + " alfa " + al + " [" + cl + "] " + Trilha(a.transform)); }
            var q2 = new SortedDictionary<string, int>(); foreach (var m in Resources.FindObjectsOfTypeAll<MonoBehaviour>()) { if (m == null || !m.isActiveAndEnabled || !m.gameObject.scene.IsValid()) continue; var t = m.GetType(); string f = ""; foreach (var n in new[] { "Update", "LateUpdate", "FixedUpdate" }) for (var b = t; b != null && b != typeof(MonoBehaviour); b = b.BaseType) if (b.GetMethod(n, BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.DeclaredOnly, null, Type.EmptyTypes, null) != null) { f += n[0]; break; }
                if (f != "") { var k = f + " " + t.Name; int z; q2.TryGetValue(k, out z); q2[k] = z + 1; } }
            foreach (var k in q2.OrderByDescending(k => k.Value)) Diz("por quadro " + k.Value + " x " + k.Key);
        }
        void Listar() {
            var d = DatabaseManager.Instance;
            foreach (var c in d.scenarioInfoTable.Table) Diz("cenario " + c.Id + " | " + c.ChapterName + " | " + c.StateValue + " | " + c.debugMapId + " " + c.debugMapSubId + " " + c.debugMapStartPointId);
            foreach (var m in d.mapInfoTable.items) Diz("mapa " + m.mapType + " " + m.id + " " + m.subId);
            Diz("batalhas " + d.battleMasterInfoTable.items.Length);
        }
        /// Espera o campo ficar jogavel (ou num evento). Devolve pelo log.
        IEnumerator EsperaCampo(string nome, float t0) {
            float lim = Time.realtimeSinceStartup + 150f; bool ok = false;
            var velho = Campo; float ate = Time.realtimeSinceStartup + 12f;   // espera o mapa anterior sair antes de procurar o novo
            while (Time.realtimeSinceStartup < ate && velho != null && Campo == velho && velho.IsFieldInitialized && velho.mode != FieldManager.Mode.Loading) yield return null;
            yield return new WaitForSecondsRealtime(1f);
            while (Time.realtimeSinceStartup < lim) {
                var f = Campo; if (f != null && f.IsFieldInitialized && (f.mode == FieldManager.Mode.FreeWalk || f.mode == FieldManager.Mode.Event)) { ok = true; break; }
                yield return null;
            }
            float dt = Time.realtimeSinceStartup - t0; yield return new WaitForSecondsRealtime(3f);
            Diz((ok ? "OK " : "FALHOU ") + nome + " em " + dt.ToString("0.0") + " s, " + Mem() + ", modo " + (Campo == null ? "-" : Campo.mode.ToString()) + ", erros " + erros + (erros > 0 ? " (" + ultimoErro + ")" : "")); erros = 0; ultimoErro = "";
        }
        IEnumerator Cenario(string id) {
            float t = Time.realtimeSinceStartup; var g = GameManager.Instance;
            typeof(GameManager).GetMethod("Clean", Tudo).Invoke(g, new object[] { false });
            var c = id == "novo" ? null : DatabaseManager.Instance.scenarioInfoTable.GetInfo(id);
            if (c != null) {
                Campo_("overrideMapId", c.debugMapId); Campo_("overrideMapSubId", c.debugMapSubId); Campo_("overrideStartPointId", c.debugMapStartPointId);
            }
            var e = (IEnumerator)typeof(GameManager).GetMethod(c == null ? "OnStartNewGame" : "ChangeFieldScene", Tudo).Invoke(g, c == null ? new object[0] : new object[] { FieldManager.MapChangeType.Script, id });
            g.StartCoroutine(e); yield return EsperaCampo("cenario " + id, t); yield return Foto("cen_" + id);
        }
        static void Campo_(string n, string v) { var f = typeof(FieldManager).GetField(n, Tudo); if (f != null) f.SetValue(null, v ?? ""); }
        IEnumerator Mapa(string id, string sub) {
            float t = Time.realtimeSinceStartup; if (Campo == null) { Diz("sem campo"); yield break; }
            Campo.StartMapChange(FieldManager.MapChangeType.Script, id, sub, "", false, true, 0.2f);
            yield return EsperaCampo("mapa " + id + "_" + sub, t); yield return Foto("mapa_" + id + "_" + sub);
        }
        /// Gravacao: cada quadro vale 1/30 s de jogo, seja qual for a velocidade do emulador; quem grava recorta entre as marcas.

        // ---- filmagem com som: marcador do numero do quadro nas 2 ultimas linhas da tela e registro de cada som que comeca (o audio e remontado depois) ----
        static bool grava; static int quadro0; static Canvas telaMarca; static readonly UnityEngine.UI.RawImage[] marca = new UnityEngine.UI.RawImage[16]; static readonly Dictionary<object, int> pedidos = new Dictionary<object, int>(); static readonly Dictionary<object, bool> caindo = new Dictionary<object, bool>();
        static void Grava(bool liga) {
            if (marca[0] == null) {
                var g = new GameObject("marca"); DontDestroyOnLoad(g); var cv = telaMarca = g.AddComponent<Canvas>(); cv.renderMode = RenderMode.ScreenSpaceOverlay; cv.sortingOrder = 32000;
                for (int i = 0; i < 16; i++) { var o = new GameObject("m" + i); o.transform.SetParent(g.transform, false); var r = o.AddComponent<UnityEngine.UI.RawImage>(); r.raycastTarget = false; var t = r.rectTransform; t.anchorMin = t.anchorMax = t.pivot = Vector2.zero; t.anchoredPosition = new Vector2(i * 8, 0); t.sizeDelta = new Vector2(8, 2); marca[i] = r; }
            }
            telaMarca.enabled = liga; quadro0 = Time.frameCount; grava = liga; if (liga) { pedidos.Clear(); caindo.Clear(); Sons(true); eixoA = new Vector2(9, 9); botA = 0; }
        }
        static void Sons(bool primeiro) {
            if (!SoundManager.EnableInstance) return; int q = Time.frameCount - quadro0;
            foreach (var nome in new[] { "sePlayers", "bgmPlayers" }) foreach (var p in (SoundPlayer[])typeof(SoundManager).GetField(nome, Tudo).GetValue(SoundManager.Instance)) {
                if (p == null) continue; int r = p.requestId, a; bool toca = p.isPlaying, f = p.isFadeOut;
                if (!pedidos.TryGetValue(p, out a)) a = primeiro && !p.isLoop ? r : -1;
                if (r != a && toca) { Diz("som " + q + " " + r + " " + p.soundId + " " + p.volume.ToString("0.000") + " " + (p.isLoop ? 1 : 0) + " " + p.audioSource.pitch.ToString("0.000") + " " + (p.mixerGroup == null ? "-" : p.mixerGroup.name.Replace(' ', '_')) + " " + nome[0]); caindo[p] = false; pedidos[p] = r; }
                bool cj; if (f && caindo.TryGetValue(p, out cj) && !cj) { caindo[p] = true; Diz("somfim " + q + " " + r + " " + ((float)typeof(SoundPlayer).GetField("fadeDuration", Tudo).GetValue(p)).ToString("0.000")); }
                if (a == -1 && !toca) pedidos[p] = r;
            }
        }
        void LateUpdate() { if (!grava) return; int q = Time.frameCount - quadro0; for (int i = 0; i < 16; i++) { bool b = i == 0 || (i > 1 && (q >> (i - 2) & 1) != 0); marca[i].canvasRenderer.SetColor(b ? Color.white : Color.black); } Sons(false); var e = Rewired.Injetor.Eixo; uint bo = Rewired.Injetor.Botoes; if (q % 2 == 0 && (e - eixoA).sqrMagnitude > 0.0004f) { eixoA = e; Diz("eixo " + q + " " + e.x.ToString("0.00") + " " + e.y.ToString("0.00")); } if (bo != botA) { botA = bo; Diz("botao " + q + " " + bo); } }
        static Vector2 eixoA; static uint botA;
        /// corte <CS050> [seg] [plano inicial] [1 = sem baloes]: toca a cutscene em tempo real do jogo e filma do primeiro ao ultimo quadro
        IEnumerator Corte(string id, float max, int plano, bool semFala) {
            uint l = Fantasian.Port.Registro.Livre(); track_editor.TrackAssetPlayer.PlayRequest(id, new track_editor.TrackAssetPlayerPlayParam { cutIndex = plano }); typeof(track_editor.TrackAssetPlayer).GetField("messageHide", Tudo).SetValue(null, semFala); float lim = Time.realtimeSinceStartup + 120f; var pt = typeof(track_editor.TrackAssetPlayer);
            while (Time.realtimeSinceStartup < lim && !(track_editor.TrackAssetPlayer.IsPlayingReal && Convert.ToInt32(pt.GetField("_playState", Tudo).GetValue(track_editor.TrackAssetPlayer.Instance)) >= 2)) yield return null;
            Time.captureFramerate = 30; Grava(true); Diz("filma INI " + id); int u = -1;
            while (track_editor.TrackAssetPlayer.IsPlayingReal && Time.frameCount - quadro0 < max * 30) { var i = track_editor.TrackAssetPlayer.Instance; int c = i.GetCutIndex(); if (c != u) { u = c; Diz("plano " + (Time.frameCount - quadro0) + " " + c + "/" + i.GetCutNum() + " quadro " + i.currentFrame + " estado " + pt.GetField("_playState", Tudo).GetValue(i)); } yield return null; }
            Diz("filma FIM " + id + " em " + (Time.frameCount - quadro0) + ", " + l + " -> " + Mem() + ", erros " + erros + (erros > 0 ? " (" + ultimoErro + ")" : "")); erros = 0; ultimoErro = ""; yield return null; Grava(false); Time.captureFramerate = 0;
            if (track_editor.TrackAssetPlayer.IsPlayingReal) track_editor.TrackAssetPlayer.Stop(); yield return new WaitForSecondsRealtime(3f);
        }
        float relata; int nq;
        void Quem(string q) {  var vq = new SortedDictionary<string, int>(); foreach (var rr in Resources.FindObjectsOfTypeAll<Renderer>()) if (rr.enabled && rr.isVisible && rr.gameObject.activeInHierarchy && rr.sharedMaterial != null) { var kq = rr.sharedMaterial.shader.name + " fila " + rr.sharedMaterial.renderQueue + " " + rr.name + " camada " + rr.gameObject.layer; int c0; vq.TryGetValue(kq, out c0); vq[kq] = c0 + 1; } foreach (var kv in vq) if (kv.Key.Contains(q)) Diz("quem " + kv.Key + " x" + kv.Value); foreach (var cq in Camera.allCameras) Diz("quem camera " + cq.name + " prof " + cq.depth + " alvo " + (cq.targetTexture == null ? "-" : cq.targetTexture.name) + " limpa " + cq.clearFlags + " mascara " + cq.cullingMask.ToString("x")); var gt = Shader.GetGlobalTexture("_GrabTexture"); Diz("quem grab " + (gt == null ? "-" : gt.name));
            nq++; Bruto(gt as RenderTexture, "grab"); Bruto(typeof(Fantasian.Compat.Tela).GetField("copia", Tudo).GetValue(null) as RenderTexture, "copia"); foreach (var o in Resources.FindObjectsOfTypeAll<GameObject>()) if (o.scene.IsValid() && (o.name.StartsWith("Quad_") || o.name.Contains("Bokeh"))) Diz("quem objeto " + o.name + " ativo " + o.activeInHierarchy + (o.GetComponent<Renderer>() == null ? "" : " fila " + o.GetComponent<Renderer>().sharedMaterial.renderQueue + " " + o.GetComponent<Renderer>().sharedMaterial.shader.name + " ligado " + o.GetComponent<Renderer>().enabled)); }
        void Bruto(RenderTexture r, string n) { if (r == null) return; var t = new Texture2D(r.width, r.height, TextureFormat.RGBA32, false); var v = RenderTexture.active; RenderTexture.active = r; t.ReadPixels(new Rect(0, 0, r.width, r.height), 0, 0); RenderTexture.active = v; File.WriteAllBytes("ux0:data/FANTASIAN/bruto_" + n + nq + "_" + r.width + "x" + r.height + ".raw", t.GetRawTextureData()); Destroy(t); }
        IEnumerator Filma(string n, float seg, int bit) {
            Time.captureFramerate = 30; yield return null; yield return null; Grava(true); Diz("filma INI " + n); if (bit >= 0) Rewired.Injetor.Botoes = 1u << bit; if (relata > 0) for (float z = 0; z < seg; z += relata) { yield return new WaitForSeconds(relata); Quem("zzz"); } else yield return new WaitForSeconds(seg); Rewired.Injetor.Botoes = 0; Diz("filma FIM " + n); yield return null; Grava(false); Time.captureFramerate = 0;
        }
        /// Anda como um jogador: escolhe um destino alcancavel, segue os cantos do caminho pelo analogico e vira aos poucos. Entra em cena ja andando.
        IEnumerator Passeia(string n, float seg, int semente) {
            var pl = Campo.fieldPlayer; var rd = new System.Random(semente); int sem2 = 0; { var em = typeof(FieldManager).GetField("enemyEncountManager", Tudo).GetValue(Campo); if (em != null) em.GetType().GetProperty("disableEncount", Tudo).SetValue(em, true, null); }
            foreach (var mb in Resources.FindObjectsOfTypeAll<MonoBehaviour>()) if (mb != null && mb.gameObject.scene.IsValid() && mb.GetType().Name.Contains("MapChange")) { foreach (var c in mb.GetComponentsInChildren<Collider>()) c.enabled = false; sem2++; }
            Vector3[] cam = null; float melhor = -1; var p0 = pl.transform.position;
            for (int i = 0; i < 260; i++) {
                double g = rd.NextDouble() * Math.PI * 2; float r = 6f + (float)rd.NextDouble() * 22f; UnityEngine.AI.NavMeshHit h; var q = new UnityEngine.AI.NavMeshPath();
                if (!UnityEngine.AI.NavMesh.SamplePosition(p0 + new Vector3((float)Math.Cos(g) * r, 0, (float)Math.Sin(g) * r), out h, 3f, UnityEngine.AI.NavMesh.AllAreas) || !UnityEngine.AI.NavMesh.CalculatePath(p0, h.position, UnityEngine.AI.NavMesh.AllAreas, q) || q.status != UnityEngine.AI.NavMeshPathStatus.PathComplete) continue;
                float L = 0; for (int k = 1; k < q.corners.Length; k++) L += Vector3.Distance(q.corners[k - 1], q.corners[k]);
                float folga = 9f, curva = 0f; for (int k = 1; k < q.corners.Length; k++) { for (float u = .1f; u < 1f; u += .2f) { UnityEngine.AI.NavMeshHit b; if (UnityEngine.AI.NavMesh.FindClosestEdge(Vector3.Lerp(q.corners[k - 1], q.corners[k], u), out b, UnityEngine.AI.NavMesh.AllAreas)) folga = Mathf.Min(folga, b.distance); } if (k > 1) curva += Vector3.Angle(q.corners[k - 1] - q.corners[k - 2], q.corners[k] - q.corners[k - 1]); }
                float nota = Mathf.Min(L, 26f) + Mathf.Min(folga, 1.5f) * 8f - curva * 0.05f; if (nota > melhor) { melhor = nota; cam = q.corners; }
            }
            if (cam == null || cam.Length < 2) { Diz("FALHOU passeio " + n); yield break; }
            Diz("passeio " + n + ": " + cam.Length + " cantos, nota " + melhor + ", saidas desligadas " + sem2); Time.captureFramerate = 30; int alvo = 1; Vector3 dir = Vector3.zero; bool ini = false; float ent = 0; int presos = 0; var ultP = p0;
            for (int f = 0; f < (int)((seg + 1f) * 30); f++) {
                var p = pl.transform.position; while (alvo < cam.Length - 1 && Vector2.Distance(new Vector2(p.x, p.z), new Vector2(cam[alvo].x, cam[alvo].z)) < 1.1f) alvo++;
                var d = cam[alvo] - p; d.y = 0; bool chegou = alvo == cam.Length - 1 && d.magnitude < 1.2f; if (chegou) { Diz("passeio " + n + " chegou no quadro " + f); break; }
                dir = f == 0 ? d.normalized : Vector3.Slerp(dir, d.normalized, 0.14f); ent = Mathf.Min(1f, ent + 0.12f);
                var cm = (Camera)typeof(VirtualPad).GetField("mainCamera", Tudo).GetValue(VirtualPad.Instance); if (cm == null) { Diz("passeio sem camera"); break; } { var fr = cm.transform.forward; fr.y = 0; fr.Normalize(); var di = new Vector3(fr.z, 0, -fr.x); Rewired.Injetor.Eixo = new Vector2(Vector3.Dot(dir, di), Vector3.Dot(dir, fr)) * ent; }
                var cp = cm.transform; var tela = cm.WorldToViewportPoint(p + Vector3.up * .8f); if (ini) Diz("pos " + f + " " + p.x.ToString("0.000") + " " + p.y.ToString("0.000") + " " + p.z.ToString("0.000") + " " + cp.position.x.ToString("0.000") + " " + cp.position.y.ToString("0.000") + " " + cp.position.z.ToString("0.000") + " " + tela.x.ToString("0.000") + " " + tela.y.ToString("0.000")); presos = (p - ultP).magnitude < .03f && f > 40 ? presos + 1 : 0; ultP = p; if (presos > 8) { Diz("passeio " + n + " preso no quadro " + f); break; }
                if (f == 30) { Grava(true); Diz("filma INI " + n); ini = true; } yield return null;
            }
            Rewired.Injetor.Eixo = Vector2.zero; if (ini) Diz("filma FIM " + n); Diz("passeio " + n + " andou " + Vector3.Distance(p0, pl.transform.position).ToString("0.0")); yield return null; Grava(false); Time.captureFramerate = 0;
        }
        IEnumerator FilmaBatalha(string id, float seg) {
            float lim = Time.realtimeSinceStartup + 90f; Campo.EncountEnemy(id, FieldManager.EncountEffectType.Default, true, () => FadeManager.Instance.FadeInColor(Color.black, 1f, 0f, default(Fader.TimeProcessMode)), true);
            while (Time.realtimeSinceStartup < lim && !(BattleDirector.EnableInstance && BattleDirector.Instance.IsReady)) yield return null;
            auto = true; yield return Filma(id, seg, -1); auto = false; Rewired.Injetor.Botoes = 0;
            var cm = FindObjectOfType<Battle.CanvasManager>(); var ft = typeof(Battle.CanvasManager).GetField("_tutorialUIShowing", BindingFlags.Instance | BindingFlags.NonPublic); int px = 0;
            while (cm != null && (bool)ft.GetValue(cm) && px++ < 40) { Rewired.Injetor.Botoes = 1u; yield return new WaitForSecondsRealtime(0.25f); Rewired.Injetor.Botoes = 0; yield return new WaitForSecondsRealtime(0.45f); }
            if (BattleDirector.EnableInstance && Campo.mode == FieldManager.Mode.Battle) BattleDirector.Instance.ExitBattle(Battle.ExitMode.Escape);
            lim = Time.realtimeSinceStartup + 60f; while (Time.realtimeSinceStartup < lim && (Campo == null || Campo.mode == FieldManager.Mode.Battle)) yield return null; yield return new WaitForSecondsRealtime(4f);
        }
        /// Joga a batalha ate o fim apertando X (ataque comum) e fotografa o andamento, o resultado e a volta.
        IEnumerator Luta(string id) {
            float t = Time.realtimeSinceStartup; int k = 0; float f = t + 20f; Campo.EncountEnemy(id, FieldManager.EncountEffectType.Default, true, () => FadeManager.Instance.FadeInColor(Color.black, 1f, 0f, default(Fader.TimeProcessMode)), true);
            while (Campo == null || Campo.mode != FieldManager.Mode.Battle) { if (Time.realtimeSinceStartup > t + 60f) { Diz("FALHOU luta " + id + ": nao entrou"); yield break; } yield return null; }
            auto = true;
            while (Time.realtimeSinceStartup < t + 400f && (Campo == null || Campo.mode == FieldManager.Mode.Battle)) { if (Time.realtimeSinceStartup > f) { f = Time.realtimeSinceStartup + 12f; yield return Foto("luta" + (k++).ToString("00")); } yield return null; }
            auto = false; Rewired.Injetor.Botoes = 0; bool fim = Campo != null && Campo.mode != FieldManager.Mode.Battle; yield return new WaitForSecondsRealtime(4f);
            Diz((fim ? "OK " : "FALHOU ") + "luta " + id + " em " + (Time.realtimeSinceStartup - t).ToString("0") + " s, " + Mem() + ", erros " + erros + (erros > 0 ? " (" + ultimoErro + ")" : "")); erros = 0; ultimoErro = ""; yield return Foto("fim_" + id);
        }
        IEnumerator Batalha(string id) {
            float t = Time.realtimeSinceStartup, lim = t + 150f; if (Campo == null) { Diz("sem campo"); yield break; }
            Campo.EncountEnemy(id, FieldManager.EncountEffectType.Default, true, () => FadeManager.Instance.FadeInColor(Color.black, 1f, 0f, default(Fader.TimeProcessMode)), true); bool ok = false;
            while (Time.realtimeSinceStartup < lim) { if (BattleDirector.EnableInstance && BattleDirector.Instance.IsReady && BattleDirector.Instance.IsPlayable) { ok = true; break; } yield return null; }
            float dt = Time.realtimeSinceStartup - t; yield return new WaitForSecondsRealtime(4f);
            Diz((ok ? "OK " : "FALHOU ") + "batalha " + id + " em " + dt.ToString("0.0") + " s, " + Mem() + ", erros " + erros + (erros > 0 ? " (" + ultimoErro + ")" : "")); erros = 0; ultimoErro = "";
            // fecha o tutorial como um jogador (X), senao a saida forcada destroi a cena com ele aberto
            var cm = FindObjectOfType<Battle.CanvasManager>(); var ft = typeof(Battle.CanvasManager).GetField("_tutorialUIShowing", BindingFlags.Instance | BindingFlags.NonPublic); int px = 0;
            while (cm != null && (bool)ft.GetValue(cm) && px++ < 40) { Rewired.Injetor.Botoes = 1u; yield return new WaitForSecondsRealtime(0.25f); Rewired.Injetor.Botoes = 0; yield return new WaitForSecondsRealtime(0.45f); }
            if (px > 0) Diz("tutorial fechado com " + px + " toques, ainda aberto: " + (cm != null && (bool)ft.GetValue(cm))); yield return new WaitForSecondsRealtime(1.5f);
            yield return Foto("bat_" + id);
            if (BattleDirector.EnableInstance) BattleDirector.Instance.ExitBattle(Battle.ExitMode.Escape);
            lim = Time.realtimeSinceStartup + 60f; while (Time.realtimeSinceStartup < lim && (Campo == null || Campo.mode == FieldManager.Mode.Battle)) yield return null;
            yield return new WaitForSecondsRealtime(4f); yield return Foto("volta_" + id);
        }
    }
}
