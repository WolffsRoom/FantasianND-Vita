/* Programas de pixel reescritos para a GPU do Vita (gxm/rapidos): mesmas contas, menos ciclos por pixel. A engine registra o original; quando o identificador dele esta em
   app0:Media/sombras.bin, o SceGxm recebe o reescrito, com os mesmos parametros nos mesmos lugares. Assim nada muda nos .pak. Incluido em fantasian_vita.c. */
#include <gxm.h>
#include <kernel.h>
static unsigned *so_idx, so_n; static void **so_mem; static SceUID so_fd = -1; int so_trocados;
/* programas que leem _GrabTexture (copia da tela): tabela por identificador, consultada a cada troca de programa */
static unsigned so_cap[1024]; static volatile unsigned so_usada = 0x80000000u;
static int so_captura(unsigned g) { unsigned i = (g * 2654435761u) >> 22; while (so_cap[i]) { if (so_cap[i] == g) return 1; i = (i + 1) & 1023; } return 0; }
static void so_pixel(SceGxmContext *c, const SceGxmFragmentProgram *p) { const unsigned *g = (const unsigned *)sceGxmFragmentProgramGetProgram(p); if (g && so_captura(g[3])) so_usada = ce_quadro; if (gx_ligado) gx_pixel(c, p); else sceGxmSetFragmentProgram(c, p); }
int FantasianCaptura(void) { unsigned d = ce_quadro - so_usada; return d > 9999 ? 9999 : (int)d; }
static int so_registra(SceGxmShaderPatcher *p, const SceGxmProgram *g, SceGxmShaderPatcherId *id)
{
    unsigned lo = 0, hi = so_n, q = ((const unsigned *)g)[3]; static int so_ncap;
    if (so_ncap < 900 && sceGxmProgramGetType(g) == SCE_GXM_FRAGMENT_PROGRAM && !so_captura(q) && sceGxmProgramFindParameterByName(g, "_GrabTexture")) { unsigned i = (q * 2654435761u) >> 22; while (so_cap[i]) i = (i + 1) & 1023; so_cap[i] = q; so_ncap++; }
    while (lo < hi) { unsigned m = (lo + hi) / 2; if (so_idx[3 * m] < q) lo = m + 1; else hi = m; }
    if (lo < so_n && so_idx[3 * lo] == q) {
        if (!so_mem[lo]) { void *b = memalign(16, so_idx[3 * lo + 2]); if (b && sceIoPread(so_fd, b, so_idx[3 * lo + 2], so_idx[3 * lo + 1]) == (int)so_idx[3 * lo + 2]) { so_mem[lo] = b; so_trocados++; } else if (b) free(b); }
        if (so_mem[lo]) { int r = sceGxmShaderPatcherRegisterProgram(p, (const SceGxmProgram *)so_mem[lo], id); if (r >= 0) return r; }
    }
    return sceGxmShaderPatcherRegisterProgram(p, g, id);
}
/* Chamado por Registro.Iniciar, antes do primeiro shader do jogo. ux0:data/FANTASIAN/sombras_originais desliga a troca, para comparar. */
int FantasianSombrasLigar(void)
{
    unsigned c[2], b, *f; SceUID t; b = eboot_base(); if (!b) return -4; f = *(unsigned **)(b + 0xB64FD4 + 0x18); if (f) { ce_ligar(f + 444 / 4); f[444 / 4 + 3] = (unsigned)so_pixel; }
    t = sceIoOpen("ux0:data/FANTASIAN/sombras_originais", SCE_O_RDONLY, 0); if (t >= 0) { sceIoClose(t); return 0; }
    so_fd = sceIoOpen("app0:Media/sombras.bin", SCE_O_RDONLY, 0); if (so_fd < 0) return so_fd; if (sceIoPread(so_fd, c, 8, 0) != 8 || c[0] != 0x44485346u) return -2;
    so_idx = (unsigned *)malloc(12 * c[1]); so_mem = (void **)calloc(c[1], sizeof(void *)); if (!so_idx || !so_mem || sceIoPread(so_fd, so_idx, 12 * c[1], 8) != (int)(12 * c[1])) return -3; so_n = c[1];
    if (f) f[444 / 4 + 5] = (unsigned)so_registra; return (int)so_n;
}
int FantasianSombras(void) { return so_n ? so_trocados : -1; }
