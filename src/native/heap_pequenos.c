/* Heap proprio para as alocacoes pequenas da engine (ate 1 KB).
   No player 2018.2.19f1 tudo que e menor que 16 KB divide o heap "Heap", feito de regioes de 1 MB. Ao sair de uma cidade, uns 3 MB de
   blocos pequenos e permanentes (programas de shader e afins) ficavam espalhados e prendiam 41 regioes. Aqui eles vao para regioes so deles.
   O codigo entra no eboot no lugar de RakPeer::RPC (rede antiga da Unity, que o jogo nao usa) e as chamadas sao desviadas por
   vpk/montar_vpk.py. Nada de endereco absoluto nem dado global: o ponteiro do heap novo fica num campo livre do LowLevelHeap (+0x20). */
typedef unsigned int u32;
typedef struct { void *pai; const char *nome; void *sce; int tipo; int modo; u32 bloco; const void *opcao; u32 a1c; void *pequenos; } LowLevelHeap;
typedef struct { u32 tam, alinha; } Opcao;
extern void *sceHeapCreateHeap_(const char *nome, u32 bloco, const void *flags, int um, int tipo, int zero);
extern void *sceHeapAlloc_(void *h, u32 tam, const Opcao *o, int rotulo);
extern int sceHeapFree_(void *h, void *p);
extern int sceHeapTem_(void *h, void *p);
extern void *LLAlloc_(LowLevelHeap *h, u32 tam, int alinha, int rotulo);
extern int LLFree_(LowLevelHeap *h, void *p, int rotulo);
extern void *LLRealloc_(LowLevelHeap *h, void *p, u32 tam, int alinha, int rotulo);
#define LIMITE 1024u
#define CABE(p) ((((const u32 *)(p))[-1] & ~3u) <= LIMITE + 64)

void *fantasian_aloca(LowLevelHeap *h, u32 tam, int alinha, int rotulo)
{
    if (tam <= LIMITE) {
        Opcao o; void *p;
        if (!h->pequenos) h->pequenos = sceHeapCreateHeap_(h->nome, h->bloco, h->opcao, 1, h->tipo, 0);
        o.tam = 8; o.alinha = (u32)alinha;
        if (h->pequenos && (p = sceHeapAlloc_(h->pequenos, tam, &o, rotulo)) != 0) return p;
    }
    return LLAlloc_(h, tam, alinha, rotulo);
}

int fantasian_libera(LowLevelHeap *h, void *p, int rotulo)
{
    if (p && h->pequenos && CABE(p) && sceHeapFree_(h->pequenos, p) == 0) return 0;
    return LLFree_(h, p, rotulo);
}

void *fantasian_realoca(LowLevelHeap *h, void *p, u32 tam, int alinha, int rotulo)
{
    if (p && h->pequenos && CABE(p) && sceHeapTem_(h->pequenos, p) == 1) {
        u32 cabe = (((u32 *)p)[-1] & ~3u) - 4, i, n; u32 *a, *b;
        if (tam <= cabe && tam + 64 > cabe) return p;
        a = (u32 *)fantasian_aloca(h, tam, alinha, rotulo); if (!a) return 0;
        b = (u32 *)p; n = ((tam < cabe ? tam : cabe) + 3) >> 2; for (i = 0; i < n; i++) a[i] = b[i];
        sceHeapFree_(h->pequenos, p); return a;
    }
    return LLRealloc_(h, p, tam, alinha, rotulo);
}
