/* Menos cenas do GXM por quadro. Cada cena custa a GPU carregar e gravar os 960x544 da cor e da profundidade em blocos, mesmo que quase nada seja desenhado. A engine fecha e reabre a
   MESMA superficie varias vezes (limpeza, ceu, cenario) e abre uma vazia no comeco do quadro. Aqui o fim da cena fica em suspenso: se a proxima for na mesma superficie, continua a
   mesma; e a cena que termina sem nenhum desenho nem comeca. So age quando a engine nao pede notificacao daquela cena. ux0:data/FANTASIAN/cenas_originais desliga, para comparar. */
#include <gxm.h>
static struct { SceGxmContext *c; unsigned f; const SceGxmRenderTarget *rt; const SceGxmValidRegion *v; SceGxmSyncObject *a, *b; const SceGxmColorSurface *cs; const SceGxmDepthStencilSurface *ds; } ce;
static volatile unsigned ce_quadro; static int ce_aberta, ce_suspensa, ce_adiada; int ce_juntas, ce_vazias;
static struct { int corte, visor; SceGxmRegionClipMode m; unsigned x, y, X, Y; float v[6]; } ce_est;        /* corte e janela pedidos antes do primeiro desenho */
static int ce_mini, ce_mudo;      /* ce_mudo: ux0:data/FANTASIAN/semdesenho, para medir so a CPU */
static int ce_comeca(void)
{
    int r; ce_adiada = 0; ce_aberta = 1; r = gx_ligado ? gx_ini(ce.c, ce.f, ce.rt, ce.v, ce.a, ce.b, ce.cs, ce.ds) : sceGxmBeginScene(ce.c, ce.f, ce.rt, ce.v, ce.a, ce.b, ce.cs, ce.ds);
    if (ce_est.corte) sceGxmSetRegionClip(ce.c, ce_est.m, ce_est.x, ce_est.y, ce_est.X, ce_est.Y);
    if (ce_est.visor) sceGxmSetViewport(ce.c, ce_est.v[0], ce_est.v[1], ce_est.v[2], ce_est.v[3], ce_est.v[4], ce_est.v[5]);
    ce_est.corte = ce_est.visor = 0; return r;
}
static int ce_termina(const SceGxmNotification *v, const SceGxmNotification *f) { ce_aberta = 0; return gx_ligado ? gx_fim(ce.c, v, f) : sceGxmEndScene(ce.c, v, f); }
static void ce_solta(void) { if (ce_suspensa) { ce_suspensa = 0; ce_termina(0, 0); } }                 /* alguem vai esperar a GPU ou trocar de quadro: fecha de verdade */
/* A engine abre o quadro com uma cena so para mandar um sceGxmMidSceneFlush. Ela vai limitada a um bloco de 32x32; se aparecer desenho, fecha e reabre inteira. */
static void ce_pequena(void) { static const SceGxmValidRegion um = { 31, 31 }; ce.v = &um; ce_mini = 1; { int c = ce_est.corte, w = ce_est.visor; ce_est.corte = ce_est.visor = 0; ce_comeca(); ce_est.corte = c; ce_est.visor = w; } ce.v = 0; }
static void ce_inteira(void) { if (ce_mini) { ce_mini = 0; ce_termina(0, 0); } ce_comeca(); }
#define COMECA if (ce_adiada || ce_mini) ce_inteira()
static int ce_ini(SceGxmContext *c, unsigned f, const SceGxmRenderTarget *rt, const SceGxmValidRegion *v, SceGxmSyncObject *a, SceGxmSyncObject *b, const SceGxmColorSurface *cs, const SceGxmDepthStencilSurface *ds)
{
    if (ce_suspensa) {
        if (c == ce.c && rt == ce.rt && cs == ce.cs && cs && (ds == ce.ds || !ds) && a == ce.a && b == ce.b && f == ce.f && !v && !ce.v) {
            const SceGxmTexture *t = (const SceGxmTexture *)((const unsigned *)cs + 8);
            ce_suspensa = 0; ce_juntas++; sceGxmSetDefaultRegionClipAndViewport(c, sceGxmTextureGetWidth(t) - 1, sceGxmTextureGetHeight(t) - 1); return 0;      /* o que BeginScene faria com o estado */
        }
        ce_solta();
    }
    ce.c = c; ce.f = f; ce.rt = rt; ce.v = v; ce.a = a; ce.b = b; ce.cs = cs; ce.ds = ds;
    ce_est.corte = ce_est.visor = 0; if (!v && cs) { ce_adiada = 1; return 0; }
    return ce_comeca();
}
static int ce_fim(SceGxmContext *c, const SceGxmNotification *v, const SceGxmNotification *f)
{
    ce.c = c;                            /* a primeira pode ter comecado antes de ligar */
    if (ce_adiada) { if (!v && !f) { ce_adiada = 0; ce_vazias++; return 0; } ce_comeca(); }
    if (ce_mini) { ce_mini = 0; return ce_termina(v, f); }
    if (!v && !f && ce_aberta && !ce_suspensa) { ce_suspensa = 1; return 0; }
    return ce_termina(v, f);
}
static int ce_desenha(SceGxmContext *c, SceGxmPrimitiveType p, SceGxmIndexFormat t, const void *d, unsigned n) { COMECA; if (ce_mudo) return 0; return gx_ligado ? gx_desenha(c, p, t, d, n) : sceGxmDraw(c, p, t, d, n); }
static int ce_exibe(SceGxmSyncObject *a, SceGxmSyncObject *b, const void *d) { ce_quadro++; ce_solta(); return gx_ligado ? gx_exibe(a, b, d) : sceGxmDisplayQueueAddEntry(a, b, d); }
static int ce_finish(SceGxmContext *c) { ce_solta(); sceGxmFinish(c); return 0; }
static int ce_pulso(const SceGxmColorSurface *s, SceGxmSyncObject *o) { ce_solta(); return sceGxmPadHeartbeat(s, o); }
static int ce_resv(SceGxmContext *c, void **p) { COMECA; return sceGxmReserveVertexDefaultUniformBuffer(c, p); }
static int ce_resf(SceGxmContext *c, void **p) { COMECA; return sceGxmReserveFragmentDefaultUniformBuffer(c, p); }
static int ce_corte(SceGxmContext *c, SceGxmRegionClipMode m, unsigned x, unsigned y, unsigned X, unsigned Y) { if (ce_adiada || ce_mini) { ce_est.corte = 1; ce_est.m = m; ce_est.x = x; ce_est.y = y; ce_est.X = X; ce_est.Y = Y; return 0; } sceGxmSetRegionClip(c, m, x, y, X, Y); return 0; }
static int ce_visor(SceGxmContext *c, float a, float b, float d, float e, float f, float g) { if (ce_adiada || ce_mini) { ce_est.visor = 1; ce_est.v[0] = a; ce_est.v[1] = b; ce_est.v[2] = d; ce_est.v[3] = e; ce_est.v[4] = f; ce_est.v[5] = g; return 0; } sceGxmSetViewport(c, a, b, d, e, f, g); return 0; }
static int ce_fila(void) { ce_solta(); return sceGxmDisplayQueueFinish(); }
static int ce_espera(const SceGxmNotification *n) { ce_solta(); return sceGxmNotificationWait(n); }
static int ce_meio(SceGxmContext *c, unsigned f, SceGxmSyncObject *o, const SceGxmNotification *n) { if (ce_adiada) ce_pequena(); return sceGxmMidSceneFlush(c, f, o, n); }
static void *const ce_tab[] = { ce_finish, ce_pulso, ce_resv, ce_resf, ce_corte, ce_visor, ce_fila, ce_espera, ce_meio, ce_solta };
static int ce_ligar(unsigned *f)          /* f: fila do eboot + 444 */
{
    SceUID t = sceIoOpen("ux0:data/FANTASIAN/cenas_originais", SCE_O_RDONLY, 0); if (t >= 0) { sceIoClose(t); return 0; }
    t = sceIoOpen("ux0:data/FANTASIAN/semdesenho", SCE_O_RDONLY, 0); if (t >= 0) { sceIoClose(t); ce_mudo = 1; }
    f[2] = (unsigned)ce_desenha; f[4] = (unsigned)ce_exibe; f[6] = (unsigned)ce_tab; f[1] = (unsigned)ce_fim; f[0] = (unsigned)ce_ini; return 1;
}
void FantasianCenas(int *s) { s[0] = ce_juntas; s[1] = ce_vazias; ce_juntas = ce_vazias = 0; }
