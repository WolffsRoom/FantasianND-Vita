// Compatibilidade Unity 2022.3 -> 2018.2.19f1 para o codigo original do FANTASIAN Neo Dimension.
// Os metodos de Fantasian.Compat.Api sao chamados pelo codigo que PatchAssembly.cs redireciona:
// <Tipo>_<Metodo>, com a instancia no primeiro parametro (ref quando o tipo e struct).
using System;
using System.Collections.Generic;
using System.IO;
using UnityEngine;
using UnityEngine.PSVita;
using UnityEngine.UI;
using UnityEngine.Experimental.Rendering;

namespace Fantasian.Compat {
    // Pontos em que o port troca Steam/Windows pelo console. Chamado por PatchPlataforma.cs.
    public static class Plataforma {
        // No lugar de Documentos/My Games/<titulo>/Steam/<id>. No Vita persistentDataPath e savedata0:,
        // que nao se copia por FTP; os dados ficam junto dos outros arquivos do port.
        public static string PastaDeSave(string titulo) {
            string raiz = Application.platform == RuntimePlatform.PSP2 ? "ux0:data/FANTASIAN" : Application.persistentDataPath;
            return raiz + "/" + titulo;
        }
        /// LanguageType do jogo mais provavel para o console; as opcoes salvas trocam depois, como antes.
        public static int IdiomaInicial() {
            switch (Application.systemLanguage) {
                case SystemLanguage.Japanese: return 0; default: return 1;    // a versao de PC so traz message_ja e message_en_us
            }
        }
    }
}

namespace UnityEngine {
    public struct RefreshRate {
        double hz;
        public RefreshRate(double v) { hz = v; }
        public double value { get { return hz; } }
    }
    [AttributeUsage(AttributeTargets.Class)]
    public sealed class ExecuteAlways : Attribute { }
}

namespace UnityEngine.Rendering {
    // So o profiler do SRDebugger usa. Sem SRP o evento nunca dispara, como no jogo original (Built-in).
    public static class RenderPipelineManager {
        public static event Action<ScriptableRenderContext, Camera[]> beginFrameRendering { add { } remove { } }
    }
}

namespace UnityEngine.Windows {
    public static class Input {
        public static void ForwardRawInput(IntPtr a, IntPtr b, uint c, IntPtr d, uint e) { }
    }
}

namespace Fantasian.Video {
    // O VideoModule da 2018.2 para PSP2 e vazio. Estes tipos tem os mesmos nomes e campos serializados dos nativos;
    // o conversor (substitutos.py) grava os objetos VideoPlayer/VideoClip como estes MonoBehaviours e tira o video do bundle.
    public enum VideoRenderMode { CameraFarPlane, CameraNearPlane, RenderTexture, MaterialOverride, APIOnly }
    public enum VideoAudioOutputMode { None, AudioSource, Direct, APIOnly }
    public class VideoClip : ScriptableObject {
        public uint videoWidth, videoHeight;
        public double videoLength, videoFrameRate;
        public string videoPath;        // relativo a StreamingAssets
        public uint width { get { return videoWidth; } }
        public uint height { get { return videoHeight; } }
        public double length { get { return videoLength; } }
        public double frameRate { get { return videoFrameRate; } }
    }

    // Quem decodifica. Sem decodificador, o relogio corre do mesmo jeito e a cena mantem a duracao original.
    public abstract class VideoSaida {
        public static Func<VideoClip, VideoSaida> Criar = c => Application.platform == RuntimePlatform.PSP2 && VideoVita.Caminho(c) != null ? VideoVita.Novo(c) : new VideoRelogio(c);
        public abstract bool Pronto { get; }
        public abstract bool Terminou { get; }
        public abstract double Tempo { get; }
        public abstract Texture Textura { get; }
        public abstract void Tocar();
        public abstract void Pausar();
        public abstract void Reiniciar();
        public abstract bool Atualizar(float velocidade);   // true: quadro novo
        public abstract void Fechar();
        public virtual void Volume(float v) { }
    }

    // PC/diagnostico: quadros <video>/00001.jpg a 5 por segundo, quando existirem; senao tela preta.
    public class VideoRelogio : VideoSaida {
        const double FPS = 5; readonly VideoClip clip; readonly string pasta; readonly Texture2D tex; double t; bool toca; int quadro = -1;
        public VideoRelogio(VideoClip c) {
            clip = c; pasta = Path.Combine(Application.streamingAssetsPath, Path.ChangeExtension(c.videoPath, null));
            tex = new Texture2D(2, 2, TextureFormat.RGB24, false); tex.SetPixels32(new Color32[] { new Color32(0,0,0,255), new Color32(0,0,0,255), new Color32(0,0,0,255), new Color32(0,0,0,255) }); tex.Apply();
        }
        public override bool Pronto { get { return true; } }
        public override bool Terminou { get { return t >= clip.length; } }
        public override double Tempo { get { return t; } }
        public override Texture Textura { get { return tex; } }
        public override void Tocar() { toca = true; }
        public override void Pausar() { toca = false; }
        public override void Reiniciar() { t = 0; quadro = -1; }
        public override bool Atualizar(float velocidade) {
            if (!toca) return false;
            if (quadro >= 0) t = Math.Min(clip.length, t + Time.unscaledDeltaTime * velocidade);
            int q = (int)(t * FPS); if (q == quadro) return false; quadro = q;
            string f = Path.Combine(pasta, (q + 1).ToString("00000") + ".jpg"); if (File.Exists(f)) tex.LoadImage(File.ReadAllBytes(f));
            return true;
        }
        public override void Fechar() { UnityEngine.Object.Destroy(tex); }
    }

    // Vita: decodificador AVC do proprio player (UnityEngine.PSVita.PSVitaVideoPlayer sobre sceAvPlayer), direto numa RenderTexture.
    // Um video por vez, como no sistema. O relogio e o do decodificador; se ele nao andar, a cena segue pelo relogio comum.
    public class VideoVita : VideoSaida {
        public static VideoSaida Novo(VideoClip c) { return new VideoVita(c); }
        static VideoVita dono;
        // Os videos ficam em ux0:data/FANTASIAN/Movie (fora do VPK); a pasta do app ainda vale como reserva.
        public static string Caminho(VideoClip c) {
            string n = c.videoPath.Replace("_4k.", "."), f = "ux0:data/FANTASIAN/" + n; if (File.Exists(f)) return f;
            if (File.Exists(Path.Combine(Application.streamingAssetsPath, n))) return "StreamingAssets/" + n;
            Debug.Log("[video] falta " + f); return null;
        }
        readonly VideoClip clip; readonly RenderTexture rt; double t, relogio, proximo; int relatos; bool aberto, toca, parado, falhou, visto; int quadroDesenho = -1; float vol = 1f, volAtual = -1f, espera;
        public VideoVita(VideoClip c) {
            clip = c; rt = new RenderTexture(960, 544, 0, RenderTextureFormat.ARGB32); rt.useMipMap = false;   // sem Create nem Clear: o decodificador recria a textura no 1o quadro, e um Clear pendente prendia a GPU
        }
        public override bool Pronto { get { return true; } }
        public override bool Terminou { get { return falhou ? relogio >= clip.length : visto && (t >= clip.length - 0.12 || relogio > clip.length + 2 && espera > 1f); } }
        public override double Tempo { get { return falhou ? Math.Min(relogio, clip.length) : t; } }
        public override Texture Textura { get { return visto && aberto ? (Texture)rt : Texture2D.blackTexture; } }
        // Filme 2D opaco em tela cheia: as cameras do mapa por baixo param (elas tomavam o quadro inteiro para nada).
        static readonly System.Collections.Generic.List<Camera> paradas = new System.Collections.Generic.List<Camera>(); static bool cobrindo;
        public static void Cobre(Texture2D[] mascara) {
            if (cobrindo || dono == null || dono.falhou || !dono.rt.IsCreated() || mascara != null && mascara.Length > 0) return;
            cobrindo = true; foreach (var c in Camera.allCameras) if (c.name == "Camera" || c.name == "PostProcessCamera" || c.name == "OrthographicCamera") { c.enabled = false; paradas.Add(c); }
            Debug.Log("[video] mapa parado sob o filme: " + paradas.Count + " cameras");
        }
        static void Descobre() { if (!cobrindo) return; cobrindo = false; foreach (var c in paradas) if (c != null) c.enabled = true; paradas.Clear(); }
        void Encerrar() { if (dono != this) return; Descobre(); Camera.onPreRender -= Desenhar; PSVitaVideoPlayer.Stop(); dono = null; aberto = false; }
        public override void Tocar() {
            toca = true;
            if (aberto) { if (parado) { PSVitaVideoPlayer.Resume(); parado = false; } return; }
            if (dono != null) dono.Encerrar();
            dono = this; aberto = true; parado = false; visto = false; t = relogio = proximo = 0; relatos = 0; espera = 0; volAtual = -1f;
            PSVitaVideoPlayer.Init(rt);
            falhou = !PSVitaVideoPlayer.Play(Caminho(clip) ?? "", PSVitaVideoPlayer.Looping.None, PSVitaVideoPlayer.Mode.RenderToTexture);
            Debug.Log("[video] " + clip.videoPath + (falhou ? " nao abriu" : " tocando"));
            if (Modo == 'p') Camera.onPreRender += Desenhar;
        }
        static char modo; public static char Modo { get { if (modo == 0) modo = File.Exists("ux0:data/FANTASIAN/videomodo") ? File.ReadAllText("ux0:data/FANTASIAN/videomodo")[0] : 'u'; return modo; } }
        int passos;     // u: no Update do script; p: antes de a camera desenhar; e: no fim do quadro
        public static void FimDoQuadro() { if (Modo == 'e' && dono != null) dono.Desenhar(null); }
        void Desenhar(Camera c) { if (dono != this || falhou || quadroDesenho == Time.frameCount) return; quadroDesenho = Time.frameCount; if (passos < 4) Debug.Log("[video] passo " + passos + " quadro " + Time.frameCount + " t " + PSVitaVideoPlayer.videoTime); passos++; if (Modo != 'n') PSVitaVideoPlayer.Update(); if (passos <= 4) Debug.Log("[video] rt " + rt.width + "x" + rt.height + " " + rt.format + " criada " + rt.IsCreated()); }
        public override void Pausar() { toca = false; if (aberto && !parado) { PSVitaVideoPlayer.Pause(); parado = true; } }
        public override void Reiniciar() { if (aberto) Encerrar(); visto = false; t = relogio = 0; }
        public override void Volume(float v) { vol = v; }
        public override bool Atualizar(float velocidade) {
            if (!toca || !aberto) return false;
            if (velocidade <= 0f) { if (!parado) { PSVitaVideoPlayer.Pause(); parado = true; } return false; }
            if (parado) { PSVitaVideoPlayer.Resume(); parado = false; }
            relogio += Time.unscaledDeltaTime * velocidade;
            if (falhou) return true;
            if (Modo == 'u' || Modo == 'n') Desenhar(null);
            if (vol != volAtual) { PSVitaVideoPlayer.SetVolume(vol); volAtual = vol; }
            double n = PSVitaVideoPlayer.videoTime / 1000.0;
            if (!visto && n != 0) Debug.Log("[video] tempo " + PSVitaVideoPlayer.videoTime + " duracao " + PSVitaVideoPlayer.videoDuration);
            if (relogio > proximo && relatos < 12) { relatos++; proximo = relogio + (relatos < 6 ? 0.5 : 3); Debug.Log("[video] relogio " + relogio.ToString("0.0") + " t " + n.ToString("0.00") + " quadro na tela " + rt.IsCreated()); }
            // No aparelho o relogio (audio) anda antes do 1o quadro. Entregar a textura antes de o decodificador cria-la deixava a interface presa a um endereco morto e o filme nao aparecia.
            if (!visto && !rt.IsCreated()) { espera += Time.unscaledDeltaTime; if (espera > 8f) { falhou = true; Debug.Log("[video] sem quadros do decodificador; segue pelo relogio"); } return false; }
            if (!visto && n != 0) Debug.Log("[video] 1o quadro com o relogio em " + relogio.ToString("0.00") + ", t " + n.ToString("0.00"));
            if (n > t && n < clip.length + 5) { t = n; visto = true; espera = 0; return true; }
            espera += Time.unscaledDeltaTime;
            if (!visto && espera > 6f) { falhou = true; Debug.Log("[video] sem quadros do decodificador; segue pelo relogio"); }
            return false;
        }
        public override void Fechar() { Encerrar(); rt.Release(); UnityEngine.Object.Destroy(rt); }
    }

    // Diagnostico: ux0:data/FANTASIAN/video (primeira letra = Modo) toca a CS_010 sobre o titulo.
    public class VideoTeste : MonoBehaviour {
        VideoVita v; Texture2D fundo; int n;
        System.Collections.IEnumerator Start() {
            var c = ScriptableObject.CreateInstance<VideoClip>(); c.videoPath = "Movie/CS_010.mp4"; c.videoLength = 130; c.videoFrameRate = 30;
            yield return new WaitForSeconds(3); v = new VideoVita(c); v.Tocar();
            while (true) { yield return new WaitForEndOfFrame(); VideoVita.FimDoQuadro(); Graphics.Blit(v.Textura, (RenderTexture)null); }
        }
        void Update() { if (v == null) return; v.Atualizar(1f); if (++n % 60 == 0) Debug.Log("[video] teste t=" + v.Tempo + " rt " + v.Textura.width + "x" + v.Textura.height); }
    }

    public class VideoPlayer : MonoBehaviour {
        public delegate void EventHandler(VideoPlayer source);
        public delegate void FrameReadyEventHandler(VideoPlayer source, long frameIdx);
        public event EventHandler prepareCompleted;
        public event EventHandler loopPointReached;
        public event FrameReadyEventHandler frameReady;
        [SerializeField] VideoClip m_VideoClip;
        [SerializeField] RenderTexture m_TargetTexture;
        [SerializeField] Renderer m_TargetMaterialRenderer;
        [SerializeField] VideoRenderMode m_RenderMode;
        [SerializeField] VideoAudioOutputMode m_AudioOutputMode;
        [SerializeField] float m_PlaybackSpeed = 1f;
        [SerializeField] bool m_PlayOnAwake;
        [SerializeField] bool m_Looping;
        VideoSaida saida; float volume = 1f; bool tocando, pausado, preparando, primeiro; AudioSource fonte;
        public VideoClip clip { get { return m_VideoClip; } set { if (m_VideoClip == value) return; Fechar(); m_VideoClip = value; } }
        public bool isLooping { get { return m_Looping; } set { m_Looping = value; } }
        public float playbackSpeed { get { return m_PlaybackSpeed; } set { m_PlaybackSpeed = value; } }
        public VideoRenderMode renderMode { get { return m_RenderMode; } set { m_RenderMode = value; } }
        public VideoAudioOutputMode audioOutputMode { get { return m_AudioOutputMode; } set { m_AudioOutputMode = value; } }
        public bool sendFrameReadyEvents { get; set; }
        public Renderer targetMaterialRenderer { get { return m_TargetMaterialRenderer; } set { m_TargetMaterialRenderer = value; } }
        public RenderTexture targetTexture { get { return m_TargetTexture; } set { m_TargetTexture = value; } }
        public bool isPlaying { get { return tocando && !pausado; } }
        public bool isPaused { get { return pausado; } }
        public bool isPrepared { get { return saida != null && saida.Pronto; } }
        public bool canSetDirectAudioVolume { get { return true; } }
        public ushort audioTrackCount { get { return (ushort)(saida != null ? 1 : 0); } }
        public double length { get { return m_VideoClip != null ? m_VideoClip.length : 0; } }
        public double time { get { return saida != null ? saida.Tempo : 0; } }
        public long frame { get { return m_VideoClip != null ? (long)(time * m_VideoClip.frameRate) : -1; } }
        public Texture texture { get { return saida != null ? saida.Textura : null; } }
        public float GetDirectAudioVolume(ushort track) { return volume; }
        public void SetDirectAudioVolume(ushort track, float v) { volume = v; }
        public void SetTargetAudioSource(ushort track, AudioSource source) { fonte = source; }
        public void Pause() { if (!tocando) return; pausado = true; saida.Pausar(); }
        public void Stop() { tocando = pausado = false; Fechar(); }
        public void Play() {
            if (m_VideoClip == null) return;
            if (!pausado) { Abrir(); saida.Reiniciar(); primeiro = true; }
            pausado = false; tocando = true; saida.Tocar();
        }
        public void Prepare() { if (m_VideoClip == null) return; Abrir(); preparando = true; }
        void Abrir() { if (saida == null) saida = VideoSaida.Criar(m_VideoClip); }
        void Fechar() { preparando = false; if (saida != null) { saida.Fechar(); saida = null; } }
        void Start() { if (m_PlayOnAwake) Play(); }
        void OnDestroy() { Fechar(); }
        void Update() {
            if (preparando && saida.Pronto) { preparando = false; if (prepareCompleted != null) prepareCompleted(this); }
            if (!tocando || pausado || saida == null) return;
            saida.Volume(m_AudioOutputMode == VideoAudioOutputMode.None ? 0f : m_AudioOutputMode == VideoAudioOutputMode.AudioSource && fonte != null ? fonte.volume : volume);
            if (saida.Atualizar(m_PlaybackSpeed)) {
                if (m_RenderMode == VideoRenderMode.RenderTexture && m_TargetTexture != null) Graphics.Blit(saida.Textura, m_TargetTexture);
                else if (m_RenderMode == VideoRenderMode.MaterialOverride && m_TargetMaterialRenderer != null && primeiro) m_TargetMaterialRenderer.material.mainTexture = saida.Textura;
                primeiro = false;
                if (sendFrameReadyEvents && frameReady != null) frameReady(this, frame);
            }
            if (saida == null || !saida.Terminou) return;
            if (loopPointReached != null) loopPointReached(this);
            if (m_Looping) { saida.Reiniciar(); saida.Tocar(); } else tocando = false;
        }
    }
}

namespace Fantasian.Compat {
    public static class Api {

        // BCL
        public static string[] String_Split(string s, char c, StringSplitOptions o) { return s.Split(new[] { c }, o); }
        public static string[] String_Split(string s, string sep, StringSplitOptions o) { return s.Split(new[] { sep }, o); }
        public static string String_TrimEnd(string s, char c) { return s.TrimEnd(new[] { c }); }
        public static bool String_Contains(string s, string v, StringComparison c) { return s.IndexOf(v, c) >= 0; }
        public static string Path_GetFullPath(string path, string basePath) { return Path.GetFullPath(Path.Combine(basePath, path)); }

        // Componentes
        static bool Found(object o) { var u = o as UnityEngine.Object; return u != null; }
        public static bool Component_TryGetComponent<T>(Component c, out T r) { r = c.GetComponent<T>(); if (Found(r)) return true; r = default(T); return false; }
        public static bool GameObject_TryGetComponent<T>(GameObject g, out T r) { r = g.GetComponent<T>(); if (Found(r)) return true; r = default(T); return false; }
        public static bool GameObject_TryGetComponent(GameObject g, Type t, out Component r) { r = g.GetComponent(t); if (r != null) return true; r = null; return false; }
        public static Component GameObject_GetComponentInParent(GameObject g, Type t, bool includeInactive) {
            for (var x = g.transform; x != null; x = x.parent)
                if (includeInactive || x.gameObject.activeInHierarchy) { var c = x.GetComponent(t); if (c != null) return c; }
            return null;
        }
        public static ulong GameObject_get_sceneCullingMask(GameObject g) { return ulong.MaxValue; }
        // Mesma propriedade, com o nome que ela tinha na 2018.
        public static void Animator_set_keepAnimatorStateOnDisable(Animator a, bool v) { a.keepAnimatorControllerStateOnDisable = v; }

        // Render
        public static Bounds Renderer_get_localBounds(Renderer r) {
            var s = r as SkinnedMeshRenderer; if (s != null) return s.localBounds;
            var f = r.GetComponent<MeshFilter>(); if (f != null && f.sharedMesh != null) return f.sharedMesh.bounds;
            return new Bounds(r.transform.InverseTransformPoint(r.bounds.center), r.bounds.size);
        }
        // So SkinnedMeshRenderer tem bounds locais gravaveis na 2018.2. MeshRenderer continua com o bounds da malha.
        public static void Renderer_set_localBounds(Renderer r, Bounds b) { var s = r as SkinnedMeshRenderer; if (s != null) s.localBounds = b; }
        public static Texture RenderSettings_get_customReflectionTexture() { return RenderSettings.customReflection; }
        public static void RenderSettings_set_customReflectionTexture(Texture t) { RenderSettings.customReflection = t as Cubemap; }
        public static RefreshRate Resolution_get_refreshRateRatio(ref Resolution r) { return new RefreshRate(r.refreshRate); }

        // Atlas: a 2018.2 usa Action<string, Action<SpriteAtlas>> como delegate proprio (RequestAtlasCallback).
        public static void SpriteAtlasManager_add_atlasRequested(Action<string, Action<UnityEngine.U2D.SpriteAtlas>> h) {
            UnityEngine.U2D.SpriteAtlasManager.atlasRequested += (tag, cb) => h(tag, cb);
        }

        // UI. SetXxxWithoutNotify: troca o evento por um vazio durante a atribuicao.
        public static void Toggle_SetIsOnWithoutNotify(Toggle t, bool v) {
            var e = t.onValueChanged; t.onValueChanged = new Toggle.ToggleEvent();
            try { t.isOn = v; } finally { t.onValueChanged = e; }
        }
        public static void Dropdown_SetValueWithoutNotify(Dropdown d, int v) {
            var e = d.onValueChanged; d.onValueChanged = new Dropdown.DropdownEvent();
            try { d.value = v; } finally { d.onValueChanged = e; }
        }
        // O estado "selected" separado so existe a partir da 2019.1; na 2018.2 ele usa o "highlighted".
        public static void ColorBlock_set_selectedColor(ref ColorBlock b, Color c) { }
        public static void SpriteState_set_selectedSprite(ref SpriteState b, Sprite s) { }
        public static void AnimationTriggers_set_selectedTrigger(AnimationTriggers t, string s) { }
        public static int Selectable_get_allSelectableCount() { return Selectable.allSelectables.Count; }
        public static int Selectable_AllSelectablesNoAlloc(Selectable[] a) {
            var l = Selectable.allSelectables; int n = Math.Min(a.Length, l.Count);
            for (int i = 0; i < n; i++) a[i] = l[i];
            return n;
        }

        // Tempo em double (so os wrappers de Lua usam)
        public static double Time_get_timeAsDouble() { return Time.time; }
        public static double Time_get_fixedTimeAsDouble() { return Time.fixedTime; }
        public static double Time_get_unscaledTimeAsDouble() { return Time.unscaledTime; }
        public static double Time_get_fixedUnscaledTimeAsDouble() { return Time.fixedUnscaledTime; }
        public static double Time_get_realtimeSinceStartupAsDouble() { return Time.realtimeSinceStartup; }
        public static double Time_get_timeSinceLevelLoadAsDouble() { return Time.timeSinceLevelLoad; }
        public static float Time_get_captureDeltaTime() { return Time.captureFramerate > 0 ? 1f / Time.captureFramerate : 0f; }
        public static void Time_set_captureDeltaTime(float v) { Time.captureFramerate = v > 0f ? Mathf.RoundToInt(1f / v) : 0; }
        // Sem acesso ao campo interno na 2018.2; so o wrapper de Lua chama.
        public static float WaitForSecondsRealtime_get_waitTime(WaitForSecondsRealtime w) { throw new NotSupportedException("WaitForSecondsRealtime.waitTime"); }
        public static void WaitForSecondsRealtime_set_waitTime(WaitForSecondsRealtime w, float v) { throw new NotSupportedException("WaitForSecondsRealtime.waitTime"); }

        // Matematica
        public static byte Color32_get_Item(ref Color32 c, int i) {
            switch (i) { case 0: return c.r; case 1: return c.g; case 2: return c.b; case 3: return c.a; }
            throw new IndexOutOfRangeException("Invalid Color32 index(" + i + ")!");
        }
        public static void Color32_set_Item(ref Color32 c, int i, byte v) {
            switch (i) { case 0: c.r = v; break; case 1: c.g = v; break; case 2: c.b = v; break; case 3: c.a = v; break;
                default: throw new IndexOutOfRangeException("Invalid Color32 index(" + i + ")!"); }
        }
        public static bool RectInt_Overlaps(ref RectInt a, RectInt b) { return b.xMin < a.xMax && b.xMax > a.xMin && b.yMin < a.yMax && b.yMax > a.yMin; }
        public static Vector2Int Vector2Int_op_Division(Vector2Int a, int b) { return new Vector2Int(a.x / b, a.y / b); }
        public static Vector2Int Vector2Int_op_Multiply(int a, Vector2Int b) { return new Vector2Int(a * b.x, a * b.y); }
        public static Vector2Int Vector2Int_op_UnaryNegation(Vector2Int a) { return new Vector2Int(-a.x, -a.y); }
        public static Vector3Int Vector3Int_op_Division(Vector3Int a, int b) { return new Vector3Int(a.x / b, a.y / b, a.z / b); }
        public static Vector3Int Vector3Int_op_Multiply(int a, Vector3Int b) { return new Vector3Int(a * b.x, a * b.y, a * b.z); }
        public static Vector3Int Vector3Int_op_UnaryNegation(Vector3Int a) { return new Vector3Int(-a.x, -a.y, -a.z); }
        public static Vector3Int Vector3Int_get_forward() { return new Vector3Int(0, 0, 1); }
        public static Vector3Int Vector3Int_get_back() { return new Vector3Int(0, 0, -1); }
    }
}
