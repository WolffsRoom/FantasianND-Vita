/* Medidor de GPU: tempo real de cada cena do GXM no aparelho (notificacao de fim de cena lida por uma thread propria) e o que cada uma desenha.
   Incluido em fantasian_vita.c; so liga com ux0:data/FANTASIAN/medir. */
#include <gxm.h>
#define GX_CENAS 48
typedef struct { unsigned short w, h, desenhos, _; unsigned indices, cor; unsigned us, instr; } GxCena;
typedef struct { unsigned guid, instr, n, indices; unsigned short cena, _; } GxProg;
static GxCena gx_cena[2][GX_CENAS]; static GxProg gx_prog[2][96]; static int gx_n, gx_np, gx_q, gx_nq[2], gx_npq[2]; static unsigned gx_guid, gx_instr, gx_quadros, gx_espera, gx_seq;
static volatile unsigned *gx_not; static unsigned gx_alvo[GX_CENAS], gx_t0[GX_CENAS], gx_fimq; static int gx_q_de[GX_CENAS]; static volatile int gx_pend_ini, gx_pend_fim; static unsigned gx_soma[GX_CENAS]; static int gx_dentro;
#define GX_BASE 448
static int gx_ligado;
static int gx_ini(SceGxmContext *c, unsigned f, const SceGxmRenderTarget *rt, const SceGxmValidRegion *v, SceGxmSyncObject *a, SceGxmSyncObject *b, const SceGxmColorSurface *cs, const SceGxmDepthStencilSurface *ds)
{
    if (gx_n < GX_CENAS) { GxCena *k = &gx_cena[gx_q][gx_n]; unsigned x0 = 0, y0 = 0, x1 = 0, y1 = 0; memset(k, 0, sizeof *k); if (cs) { const SceGxmTexture *t = (const SceGxmTexture *)((const unsigned *)cs + 8); x1 = sceGxmTextureGetWidth(t); y1 = sceGxmTextureGetHeight(t); } k->w = (unsigned short)x1; k->h = (unsigned short)y1; (void)x0; (void)y0; k->cor = cs ? (unsigned)sceGxmColorSurfaceGetFormat(cs) : 0; }
    gx_dentro = 1; return sceGxmBeginScene(c, f, rt, v, a, b, cs, ds);
}
static int gx_fim(SceGxmContext *c, const SceGxmNotification *v, const SceGxmNotification *f)
{
    SceGxmNotification n; int prox = (gx_pend_fim + 1) % GX_CENAS;
    if (!f && gx_n < GX_CENAS && prox != gx_pend_ini) { int i = gx_pend_fim; n.address = &gx_not[GX_BASE + i]; n.value = ++gx_seq; gx_alvo[i] = n.value; gx_t0[i] = sceKernelGetProcessTimeLow(); gx_q_de[i] = gx_n; f = &n; gx_pend_fim = prox; }
    gx_n++; gx_dentro = 0; return sceGxmEndScene(c, v, f);
}
static int gx_desenha(SceGxmContext *c, SceGxmPrimitiveType p, SceGxmIndexFormat t, const void *d, unsigned n)
{
    if (gx_n < GX_CENAS) { GxCena *k = &gx_cena[gx_q][gx_n]; int i; k->desenhos++; k->indices += n; if (gx_instr > k->instr) k->instr = gx_instr;
        for (i = 0; i < gx_np; i++) if (gx_prog[gx_q][i].guid == gx_guid && gx_prog[gx_q][i].cena == gx_n) break;
        if (i < 96) { GxProg *g = &gx_prog[gx_q][i]; if (i == gx_np) { gx_np++; g->guid = gx_guid; g->instr = gx_instr; g->n = g->indices = 0; g->cena = (unsigned short)gx_n; } g->n++; g->indices += n; } }
    return sceGxmDraw(c, p, t, d, n);
}
static void gx_pixel(SceGxmContext *c, const SceGxmFragmentProgram *p) { const unsigned *g = (const unsigned *)sceGxmFragmentProgramGetProgram(p); if (g) { gx_guid = g[3]; gx_instr = g[15]; } sceGxmSetFragmentProgram(c, p); }
static int gx_exibe(SceGxmSyncObject *a, SceGxmSyncObject *b, const void *d)
{
    unsigned t = sceKernelGetProcessTimeLow(); int r = sceGxmDisplayQueueAddEntry(a, b, d); gx_espera += sceKernelGetProcessTimeLow() - t;
    gx_nq[gx_q] = gx_n < GX_CENAS ? gx_n : GX_CENAS; gx_npq[gx_q] = gx_np; gx_q ^= 1; gx_n = gx_np = 0; gx_quadros++; return r;
}
static int gx_vigia(SceSize s, void *p)
{
    unsigned ult = 0;
    for (;;) { while (gx_pend_ini != gx_pend_fim) { int i = gx_pend_ini; unsigned t, a; if ((int)(gx_not[GX_BASE + i] - gx_alvo[i]) < 0) break; t = sceKernelGetProcessTimeLow(); a = gx_t0[i]; if ((int)(ult - a) > 0) a = ult; gx_soma[gx_q_de[i]] += t - a; ult = t; gx_pend_ini = (i + 1) % GX_CENAS; } sceKernelDelayThread(150); }
}
/* saida: [0] quadros, [1] us parado esperando a fila de exibicao (GPU/vsync), [2] cenas, depois 6 por cena: w<<16|h, desenhos, indices, instrucoes do shader mais longo, us de GPU, formato */
int FantasianGpu(int *s, int ligar)
{
    int i, n; unsigned b = eboot_base(), *f; if (!b) return -1; f = *(unsigned **)(b + 0xB64FD4 + 0x18); if (!f) return -1;
    if (ligar) { SceUID t; if (gx_not) return 0; gx_not = sceGxmGetNotificationRegion(); if (!gx_not) return -1; t = sceKernelCreateThread("FantasianGpu", gx_vigia, 70, 0x1000, 0, SCE_KERNEL_CPU_MASK_USER_1, 0); if (t < 0) return t; sceKernelStartThread(t, 0, 0);
        f += 444 / 4; if (!f[6]) { f[1] = (unsigned)gx_fim; f[2] = (unsigned)gx_desenha; f[4] = (unsigned)gx_exibe; f[0] = (unsigned)gx_ini; } gx_ligado = 1; return 1; }
    s[0] = (int)gx_quadros; s[1] = (int)gx_espera; gx_quadros = gx_espera = 0; n = gx_nq[gx_q ^ 1]; s[2] = n;
    for (i = 0; i < n; i++) { GxCena *k = &gx_cena[gx_q ^ 1][i]; int *o = s + 3 + 6 * i; o[0] = k->w << 16 | k->h; o[1] = k->desenhos; o[2] = (int)k->indices; o[3] = (int)k->instr; o[4] = (int)gx_soma[i]; o[5] = (int)k->cor; }
    memset(gx_soma, 0, sizeof gx_soma); return n;
}
int FantasianGpuProgramas(int *s) { int i, q = gx_q ^ 1, n = gx_npq[q]; for (i = 0; i < n; i++) { GxProg *g = &gx_prog[q][i]; s[5 * i] = g->cena; s[5 * i + 1] = (int)g->guid; s[5 * i + 2] = (int)g->instr; s[5 * i + 3] = (int)g->n; s[5 * i + 4] = (int)g->indices; } return n; }
