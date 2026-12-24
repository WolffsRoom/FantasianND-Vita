/* Pontes do eboot para o medidor de GPU (native/gpu_medidor.c, no suprx). Ponteiro nulo = chamada original direta. Resolvido por vpk/pequenos.py. */
typedef unsigned int u32;
typedef struct { char antes[444]; void *gx[7]; } Fila; extern Fila fila;
typedef int (*F8)(u32, u32, u32, u32, u32, u32, u32, u32); typedef int (*F5)(u32, u32, u32, u32, u32); typedef int (*F3)(u32, u32, u32); typedef int (*F2)(u32, u32);
extern int sceGxmBeginScene(u32, u32, u32, u32, u32, u32, u32, u32), sceGxmEndScene(u32, u32, u32), sceGxmDraw(u32, u32, u32, u32, u32), sceGxmSetFragmentProgram(u32, u32), sceGxmDisplayQueueAddEntry(u32, u32, u32), sceGxmShaderPatcherRegisterProgram(u32, u32, u32),
    sceGxmFinish(u32), sceGxmPadHeartbeat(u32, u32), sceGxmReserveVertexDefaultUniformBuffer(u32, u32), sceGxmReserveFragmentDefaultUniformBuffer(u32, u32), sceGxmSetRegionClip(u32, u32, u32, u32, u32, u32), sceGxmSetViewport(u32, float, float, float, float, float, float),
    sceGxmDisplayQueueFinish(void), sceGxmNotificationWait(u32), sceGxmMidSceneFlush(u32, u32, u32, u32),
    sceGxmTransferCopy(u32, u32, u32, u32, u32, u32, u32, u32, u32, u32, u32, u32, u32, u32, u32, u32, u32, u32, u32, u32);
int fantasian_gx_ini(u32 a, u32 b, u32 c, u32 d, u32 e, u32 f, u32 g, u32 h) { void *p = fila.gx[0]; return p ? ((F8)p)(a, b, c, d, e, f, g, h) : sceGxmBeginScene(a, b, c, d, e, f, g, h); }
int fantasian_gx_fim(u32 a, u32 b, u32 c) { void *p = fila.gx[1]; return p ? ((F3)p)(a, b, c) : sceGxmEndScene(a, b, c); }
int fantasian_gx_desenha(u32 a, u32 b, u32 c, u32 d, u32 e) { void *p = fila.gx[2]; return p ? ((F5)p)(a, b, c, d, e) : sceGxmDraw(a, b, c, d, e); }
int fantasian_gx_pixel(u32 a, u32 b) { void *p = fila.gx[3]; return p ? ((F2)p)(a, b) : sceGxmSetFragmentProgram(a, b); }
int fantasian_gx_exibe(u32 a, u32 b, u32 c) { void *p = fila.gx[4]; return p ? ((F3)p)(a, b, c) : sceGxmDisplayQueueAddEntry(a, b, c); }
int fantasian_gx_registra(u32 a, u32 b, u32 c) { void *p = fila.gx[5]; return p ? ((F3)p)(a, b, c) : sceGxmShaderPatcherRegisterProgram(a, b, c); }       /* shaders reescritos: native/sombras.c */
/* native/cenas.c (cenas juntadas): tabela em gx[6] */
#define TAB(i) void **t = (void **)fila.gx[6]
typedef int (*F1)(u32); typedef int (*F4)(u32, u32, u32, u32); typedef int (*F6)(u32, u32, u32, u32, u32, u32); typedef int (*FV)(u32, float, float, float, float, float, float);
int fantasian_gx_finish(u32 a) { TAB(0); return t ? ((F1)t[0])(a) : sceGxmFinish(a); }
int fantasian_gx_pulso(u32 a, u32 b) { TAB(1); return t ? ((F2)t[1])(a, b) : sceGxmPadHeartbeat(a, b); }
int fantasian_gx_resv(u32 a, u32 b) { TAB(2); return t ? ((F2)t[2])(a, b) : sceGxmReserveVertexDefaultUniformBuffer(a, b); }
int fantasian_gx_resf(u32 a, u32 b) { TAB(3); return t ? ((F2)t[3])(a, b) : sceGxmReserveFragmentDefaultUniformBuffer(a, b); }
int fantasian_gx_corte(u32 a, u32 b, u32 c, u32 d, u32 e, u32 f) { TAB(4); return t ? ((F6)t[4])(a, b, c, d, e, f) : sceGxmSetRegionClip(a, b, c, d, e, f); }
int fantasian_gx_visor(u32 a, float b, float c, float d, float e, float f, float g) { TAB(5); return t ? ((FV)t[5])(a, b, c, d, e, f, g) : sceGxmSetViewport(a, b, c, d, e, f, g); }
int fantasian_gx_fila(void) { TAB(6); return t ? ((int (*)(void))t[6])() : sceGxmDisplayQueueFinish(); }
int fantasian_gx_espera(u32 a) { TAB(7); return t ? ((F1)t[7])(a) : sceGxmNotificationWait(a); }
int fantasian_gx_meio(u32 a, u32 b, u32 c, u32 d) { TAB(8); return t ? ((F4)t[8])(a, b, c, d) : sceGxmMidSceneFlush(a, b, c, d); }
int fantasian_gx_copia(u32 a, u32 b, u32 c, u32 d, u32 e, u32 f, u32 g, u32 h, u32 i, u32 j, u32 k, u32 l, u32 m, u32 n, u32 o, u32 p, u32 q, u32 r, u32 s, u32 v) { TAB(9); if (t) ((void (*)(void))t[9])(); return sceGxmTransferCopy(a, b, c, d, e, f, g, h, i, j, k, l, m, n, o, p, q, r, s, v); }
