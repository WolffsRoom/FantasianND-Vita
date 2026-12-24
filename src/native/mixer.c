/* Mixer do FMOD sem trabalho inutil. No Vita (24/12/2026) a thread de mixagem gastou 422 s de CPU em 909 s: os dois SFX Reverb do MainAudioMixer (SE/Default e Voice) processavam
   o tempo todo, mesmo com Room = -10000 (mudos, o normal do jogo), e o volume/medidor de cada grupo chamava fabsf/fmaxf da libc por amostra.
   Essa thread divide o nucleo 2 com a de carregamento (UnityPreload), com prioridade maior. O som que sai e o mesmo. Resolvido por vpk/pequenos.py. */
typedef unsigned int u32;
typedef struct { char da_sincronia[396]; struct { const void *quem; u32 zeros; } s[4]; u32 lManter, lFeitas, lPuladas, lUs; } Fila;     /* sobra do mesmo bloco de .bss */
extern Fila fila;
extern int fantasian_sfx_original(void *t, const float *e, float *s, u32 n, int ce, int cs);

int fantasian_sfx(char *t, const float *e, float *s, u32 n, int ce, int cs)
{
    const int *p = *(const int **)(t + 0x6DC); u32 q = n * (u32)ce, i, k; float seco; int ref, rev;
    if (!e || !p) return fantasian_sfx_original(t, e, s, n, ce, cs);
    ref = p[4]; rev = p[6]; if (rev > ref) ref = rev;
    if (p[0] + ref > -8000) {       /* audivel (mais de -80 dB): so descansa quando a entrada esta muda ha mais tempo que a cauda */
        for (k = 0; k < 4; k++) if (fila.s[k].quem == t || !fila.s[k].quem) break;
        if (k == 4) return fantasian_sfx_original(t, e, s, n, ce, cs);
        fila.s[k].quem = t;
        for (i = 0; i < q; i++) if (*(const u32 *)&e[i] << 1 > 0x6A000000u) break;        /* |x| > ~3e-8 */
        if (i < q) fila.s[k].zeros = 0; else if (fila.s[k].zeros < 0x40000000u) fila.s[k].zeros += n;
        if (fila.s[k].zeros < (u32)((((const float *)p)[2] + 1.0f) * 48000.0f)) return fantasian_sfx_original(t, e, s, n, ce, cs);
    }
    seco = *(const float *)(t + 0x754);
    for (i = 0; i < q; i++) s[i] = e[i] * seco;
    return 0;
}

typedef struct { float pico, picoSeg, rms, rmsSeg; int c1, c2; } Canal;
typedef struct { float alvo, vol, kRms, kPico, kSeg, nivel; int seg; u32 modo; int conta; Canal c[8]; float mPico, mPicoSeg, mRms, mRmsSeg; } Grupo;
static inline float mod(float x) { return x < 0 ? -x : x; }
#define FIO 1e-16f              /* 0x24e69595: afasta os denormais */

int fantasian_grupo(char *est, const float *e, float *s, u32 n, int ce, int cs)
{
    Grupo *g = *(Grupo **)(est + 0x1C); u32 i, q = n * (u32)cs; int k, m = cs < 8 ? cs : 8; (void)ce;
    if ((g->modo & 1) && mod(g->alvo - 1.0f) >= 0.001f && n) {
        float v = g->vol, d = (g->alvo - v) / (float)n; const float *x = e; float *y = s;
        if (d == 0) for (i = 0; i < q; i++) y[i] = x[i] * v;
        else for (i = 0; i < n; i++, v += d) for (k = 0; k < cs; k++) *y++ = *x++ * v;
        g->vol = v;
    } else if (s != e) for (i = 0; i < q; i++) s[i] = e[i];
    if (g->modo & 2) {
        const float *x = s;
        for (i = 0; i < n; i++) {
            float a = 0, b = 0, c = 0, d = 0;
            for (k = 0; k < m; k++) {
                Canal *z = &g->c[k]; float v = *x++, w = mod(v), r = (v * v - z->rms) * g->kRms + FIO + z->rms;
                z->rms = r; if (r > z->rmsSeg) { z->rmsSeg = r; z->c2 = g->seg; } else if (--z->c2 < 0) z->rmsSeg = z->rmsSeg * g->kSeg + FIO;
                if (w < z->pico) w = z->pico * g->kPico + FIO;
                z->pico = w; if (w > z->picoSeg) { z->picoSeg = w; z->c1 = g->seg; } else if (--z->c1 < 0) z->picoSeg = z->picoSeg * g->kSeg + FIO;
                if (r > c) c = r; if (z->rmsSeg > d) d = z->rmsSeg; if (w > a) a = w; if (z->picoSeg > b) b = z->picoSeg;
            }
            g->mPico = a; g->mPicoSeg = b; g->mRms = c; g->mRmsSeg = d;
        }
    }
    if (g->modo & 4) {
        const float *x = s; float v = g->nivel, r = g->kRms;
        for (i = 0; i < n; i++) { float a = 0; for (k = 0; k < cs; k++) { float w = mod(*x++); if (w > a) a = w; } v += (a * a - v) * r + FIO; }
        g->nivel = v; if (g->conta > 0) { g->conta -= (int)n; if (g->conta < 0) g->conta = 0; }
    }
    return 0;
}

/* So para o emulador (v3k/sinc.sh troca sceGxmNotificationWait por isto): o Vita3K perde a notificacao de sceGxmMidSceneFlush; espera ate 400 ms pela GPU. */
extern int sceKernelDelayThread(u32 us);
int fantasian_espera_emulador(volatile u32 **p) { int i; for (i = 0; i < 200 && *p[0] != (u32)p[1]; i++) sceKernelDelayThread(2000); return 0; }

/* UnloadUnusedAssetsOperation::IntegrateMainThread. A engine faz uma varredura completa (todos os objetos nativos e C#, segundos no Vita) no fim de todo LoadScene, e o jogo
   (SceneLoader) pede outra logo em seguida: a da engine e dispensada. a = 3 marca a pedida pelo jogo (pequenos.py troca o argumento em Resources::UnloadUnusedAssets). */
extern void fantasian_limpeza_original(int a, int b);
extern unsigned long long fantasian_hora(void);        /* GetProfilerTimev */
void fantasian_limpeza(int a, int b)
{
    u32 t;
    if (a != 3 && !fila.lManter) { fila.lPuladas++; return; }
    t = (u32)fantasian_hora(); fantasian_limpeza_original(1, b); fila.lUs += (u32)fantasian_hora() - t; fila.lFeitas++;
}
