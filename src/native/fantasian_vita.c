/* Apoio nativo do port. O embrulho de psp2_get_mem e o do NotHuman-Vita (VitaHeap.c): devolver NULL deixa o
   coletor tentar um bloco menor e recolher antes de declarar falta de memoria. */
#include <kernel.h>
#include <mspace.h>
#include <stdlib.h>
int sceClibPrintf(const char *fmt, ...);

static unsigned gc_bytes, phycont;

void *__wrap_psp2_get_mem(size_t bytes)
{
    /* Bloco proprio do kernel, fora do heap da libc: memalign ali deixava ~34 MB de sobra entre os blocos do coletor. */
    SceKernelAllocMemBlockOpt o; void *p = 0; SceUID b;
    /* Os 26 MB de PHYCONT ficam parados: a Unity nao usa. 16 MB vao para o coletor (unidade de 1 MB) e o resto fica para o video. */
    if (bytes >= 0xC0000 && phycont + ((bytes + 0xFFFFF) & ~0xFFFFF) <= 16u << 20) {
        unsigned t = (bytes + 0xFFFFF) & ~0xFFFFF; b = sceKernelAllocMemBlock("FantasianGC", SCE_KERNEL_MEMBLOCK_TYPE_USER_MAIN_PHYCONT_RW, t, 0);
        if (b >= 0 && sceKernelGetMemBlockBase(b, &p) >= 0) { phycont += t; gc_bytes += bytes; return p; }
    }
    bytes = (bytes + 0xFFFF) & ~0xFFFF;
    sceClibMemset(&o, 0, sizeof o); o.size = sizeof o; o.attr = SCE_KERNEL_ALLOC_MEMBLOCK_ATTR_HAS_ALIGNMENT; o.alignment = 0x10000;
    b = sceKernelAllocMemBlock("FantasianGC", SCE_KERNEL_MEMBLOCK_TYPE_USER_RW, bytes, &o);
    if (b >= 0) sceKernelGetMemBlockBase(b, &p);
    if (p) gc_bytes += bytes; else sceClibPrintf("[FANTASIAN] GC pediu %u KB e nao havia\n", (unsigned)(bytes >> 10));
    return p;
}

/* saida: livre main, livre cdram, livre phycont, heap da libc em uso, heap da libc total, heap do GC (bytes) */
void FantasianMemoria(unsigned *saida)
{
    SceKernelFreeMemorySizeInfo i; struct malloc_managed_size m;
    i.size = sizeof(i); sceKernelGetFreeMemorySize(&i); malloc_stats(&m);
    saida[0] = i.sizeMain; saida[1] = i.sizeCdram; saida[2] = i.sizePhycont;
    saida[3] = m.current_inuse_size; saida[4] = m.current_system_size; saida[5] = gc_bytes;
}

/* O coletor cresce em 1/divisor do tamanho atual; com o padrao (3) sobravam ~20 MB vazios depois do carregamento. */
void GC_set_free_space_divisor(unsigned long n);
void FantasianPrepararColetor(int divisor) { GC_set_free_space_divisor((unsigned long)divisor); }

void FantasianEscrever(const char *t) { sceClibPrintf("[FANTASIAN] %s\n", t); }

/* Fecha os arquivos serializados dos AssetBundles abertos. Cada um segura dois buffers de leitura e um bloco do pacote (ate ~27 KB;
   com 1.660 bundles, ~30 MB), so para o caso de alguem ler mais alguma coisa. A engine reabre sozinha quando precisa: e a mesma
   rotina que Resources.UnloadUnusedAssets chama. So roda com a fila de carregamento vazia. Enderecos do player 2018.2.19f1. */
void *il2cpp_resolve_icall(const char *nome);
static unsigned eboot_base(void)
{
    /* a engine registra suas funcoes no il2cpp; uma delas, de endereco conhecido, da a base do eboot */
    static unsigned base; if (!base) { unsigned f = (unsigned)il2cpp_resolve_icall("UnityEngine.AssetBundle::Unload"); if (f) base = f - 0x4D45DB; }
    return base;
}
int FantasianFecharArquivos(void)
{
    unsigned b = eboot_base(); if (b != 0x81000000u && (b & 0xFFF)) { sceClibPrintf("[FANTASIAN] base do eboot inesperada %08x\n", b); return -1; } if (!b) return -1;
    void *p = ((void *(*)(void))(b + 0x32BB3D))();                               /* GetPreloadManager */
    if (((int (*)(void *))(b + 0x32C75F))(p)) return 0;                          /* PreloadManager::IsLoadingOrQueued */
    {
        /* LoadFileStream marca os arquivos de AssetBundle (+0x32) para nao serem fechados aqui. O nome guardado e o proprio caminho
           archive:/..., e as opcoes de abertura sao as mesmas do caminho normal, entao a reabertura automatica serve para eles. */
        char *pm = (char *)((void *(*)(void))(b + 0x4389FB))(); char *v; unsigned n, i;
        ((void (*)(void *))(b + 0x37540D))(pm + 0x68);                           /* Mutex::Lock: outra thread pode estar aumentando a lista */
        v = *(char **)(pm + 4); n = *(unsigned *)(pm + 0xC);
        for (i = 0; i < n; i++, v += 0x18) { char *f = *(char **)v; if (f) f[0x32] = 0; }
        ((void (*)(void *))(b + 0x37541D))(pm + 0x68);                           /* Mutex::Unlock */
        ((void (*)(void *))(b + 0x441977))(pm);                                  /* PersistentManager::UnloadNonDirtyStreams */
    }
    return 1;
}

/* Diagnostico: lista os blocos do kernel por tipo e tamanho; com arquivo, grava o conteudo dos blocos RW. */
#include <kernel/iofilemgr.h>
void FantasianBlocos(const char *arquivo)
{
    static struct { unsigned tipo, tam, n; } g[256]; int ng = 0, i; unsigned a = 0x60000000u; SceUID fd = -1;
    if (arquivo) fd = sceIoOpen(arquivo, SCE_O_WRONLY | SCE_O_CREAT | SCE_O_TRUNC, 0777);
    while (a < 0xF0000000u) {
        SceKernelMemBlockInfo b; b.size = sizeof b;
        if (sceKernelGetMemBlockInfoByAddr((void *)a, &b) < 0 || !b.mappedSize) { a += 0x40000; continue; }
        for (i = 0; i < ng && (g[i].tipo != (unsigned)b.type || g[i].tam != b.mappedSize); i++);
        if (i == ng && ng < 256) { g[ng].tipo = b.type; g[ng].tam = b.mappedSize; g[ng++].n = 0; }
        if (i < 256) g[i].n++;
        if (fd >= 0 && (b.type == SCE_KERNEL_MEMBLOCK_TYPE_USER_RW || b.type == SCE_KERNEL_MEMBLOCK_TYPE_USER_RW_UNCACHE || (unsigned)b.type == 0x09408060u)) {
            unsigned h[4]; h[0] = 0x4B4C4246; h[1] = (unsigned)b.mappedBase; h[2] = b.mappedSize; h[3] = b.type; sceIoWrite(fd, h, 16); sceIoWrite(fd, b.mappedBase, b.mappedSize);
        }
        a = (unsigned)b.mappedBase + b.mappedSize;
    }
    if (fd >= 0) sceIoClose(fd);
    for (i = 0; i < ng; i++) sceClibPrintf("[FANTASIAN] [bloco] tipo %08x %u KB x%u\n", g[i].tipo, g[i].tam >> 10, g[i].n);
}

/* A Unity do Vita guarda um descritor real por caminho (FileHandleManager) e so conta quem usa DEPOIS de soltar a trava: se uma thread
   abre o arquivo enquanto outra fecha o ultimo uso, sobra ponteiro para memoria liberada. Com um arquivo por bundle nao acontece; com
   milhares de bundles em poucos .pak, sim. Um uso permanente por .pak faz a conta nunca chegar a zero. */
int FantasianPrenderArquivo(const char *caminho)
{
    static char acessor[32][0x600] __attribute__((aligned(16))); static int n; unsigned b = eboot_base(); char *a;
    if (!b || n >= 32) return 0; a = acessor[n++];
    ((void (*)(void *))(b + 0x3A39C9))(a);                                                  /* FileAccessor::FileAccessor */
    return ((int (*)(void *, const char *, int, int))(b + 0x3A55FB))(a, caminho, 0, 0) & 255;   /* FileAccessor::Open, leitura */
}

int sceClibSnprintf(char *, size_t, const char *, ...);
/* Rastro das excecoes do C# (o il2cpp de Release nao guarda pilha): com ux0:data/FANTASIAN/medir, escreve os enderecos de retorno achados
   na pilha, relativos a esta funcao. diag/pilha.py traduz pelo mapa do link. */
void FantasianPilha(const void *topo, const char *nome)
{
    static int liga; const unsigned *p = (const unsigned *)topo; unsigned eu = (unsigned)FantasianPilha & ~1u, i, n = 0; char t[1000]; int k = 0; const unsigned *fim;
    if (!liga) { SceIoStat s; liga = sceIoGetstat("ux0:data/FANTASIAN/medir", &s) >= 0 ? 1 : -1; }
    if (liga < 0) return;
    { SceKernelThreadInfo ti; ti.size = sizeof ti; if (sceKernelGetThreadInfo(sceKernelGetThreadId(), &ti) < 0) return; fim = (const unsigned *)((char *)ti.pStack + ti.stackSize); }
    for (i = 0; i < 900 && n < 80 && k < 980 && p + i < fim; i++) {
        unsigned v = p[i];
        if ((v & 1) && v - eu + 0x1800000u < 0x3000000u) { k += sceClibSnprintf(t + k, sizeof t - k, " %x", v - eu); n++; }
    }
    sceClibPrintf("[FANTASIAN] [pilha] %s%s\n", nome, k ? t : "");
}

/* O il2cpp do PSP2 deixou Time::GetSystemTimeAsFileTime sem implementar: DateTime.Now dava 01/01/1601 mais o tempo de execucao, e os saves
   saiam com essa data. O fuso do app e fixo em UTC (etc/localtime), entao aqui ja vai a hora local do aparelho. Unidade: 100 ns desde 1601. */
#include <rtc.h>
long long __wrap__ZN6il2cpp2os4Time23GetSystemTimeAsFileTimeEv(void)
{
    SceRtcTick u, l; if (sceRtcGetCurrentTick(&u) < 0) return 0; if (sceRtcConvertUtcToLocalTime(&u, &l) < 0) l = u;
    return (long long)l.tick * 10 - 504911232000000000LL;
}

/* Diagnostico (medir): quantos objetos de sincronia o kernel ainda aceita. Cria ate falhar (ou ate o teto) e apaga tudo em seguida. */
void FantasianLimites(int *saida)
{
    enum { TETO = 3000 }; static SceUID s[TETO]; SceKernelLwMutexWork *w = (SceKernelLwMutexWork *)memalign(8, sizeof(SceKernelLwMutexWork) * TETO); int i, n, r = 0;
    for (n = 0; n < TETO; n++) if ((r = s[n] = sceKernelCreateSema("fnl", 0, 0, 1, 0)) < 0) break;
    saida[0] = n; saida[1] = r < 0 ? r : 0; for (i = 0; i < n; i++) sceKernelDeleteSema(s[i]);
    saida[2] = saida[3] = 0; if (!w) return;
    for (n = 0, r = 0; n < TETO; n++) if ((r = sceKernelCreateLwMutex(&w[n], "fnl", 0, 0, 0)) < 0) break;
    saida[2] = n; saida[3] = r < 0 ? r : 0; for (i = 0; i < n; i++) sceKernelDeleteLwMutex(&w[i]);
    free(w);
}

/* Quantos semaforos do kernel a sincronia da engine (native/sincronia.c, no eboot) ja precisou criar; o teto e 96. */
int FantasianVagas(void)
{
    unsigned b = eboot_base(); const int *f; int i, n = 0; if (!b) return -1; f = *(const int **)(b + 0xB64FD4 + 0x18); if (!f) return -1;
    for (i = 0; i < 96; i++) if (f[3 + i] > 0) n++; return n;
}

/* Varreduras de assets nao usados (native/mixer.c, fantasian_limpeza): feitas, puladas e microssegundos; manter = 1 faz a engine voltar a varrer em todo LoadScene. */
void FantasianLimpezas(int manter, unsigned *s)
{
    unsigned b = eboot_base(), *f; s[0] = s[1] = s[2] = 0; if (!b) return; f = *(unsigned **)(b + 0xB64FD4 + 0x18); if (!f) return;
    f += 396 / 4 + 8; f[0] = (unsigned)manter; s[0] = f[1]; s[1] = f[2]; s[2] = f[3];
}

/* ---- Clocks e tempo de CPU ----
   A Unity so chama scePowerSetConfigurationMode; as funcoes de frequencia existem no ScePower do sistema, mas nao na biblioteca de ligacao do SDK
   (native/clock traz os stubs, com os NIDs publicos). 444/222/222/166 sao os valores que os jogos comerciais mais pesados usam. */
#include <string.h>
#include "clock/clock.h"
static int relogio_antes[4]; static unsigned relogio_ini;
static void relogio_poe(int cpu, int bus, int gpu, int xbar)
{
    if (cpu > 0) ClockSetArm(cpu); if (bus > 0) ClockSetBus(bus); if (gpu > 0) ClockSetGpu(gpu); if (xbar > 0) ClockSetXbar(xbar);
}
/* Ao carregar o modulo, antes do il2cpp e da engine: o carregamento inteiro ja corre no relogio alto. */
__attribute__((constructor)) static void relogio_cedo(void)
{
    relogio_antes[0] = ClockGetArm(); relogio_antes[1] = ClockGetBus(); relogio_antes[2] = ClockGetGpu(); relogio_antes[3] = ClockGetXbar();
    relogio_ini = sceKernelGetProcessTimeLow(); relogio_poe(444, 222, 222, 166);
}
void FantasianRelogios(int cpu, int bus, int gpu, int xbar, int *s)
{
    int k; for (k = 0; k < 4; k++) s[k] = relogio_antes[k];
    relogio_poe(cpu, bus, gpu, xbar);
    s[4] = ClockGetArm(); s[5] = ClockGetBus(); s[6] = ClockGetGpu(); s[7] = ClockGetXbar(); s[8] = (int)(relogio_ini / 1000);
}
unsigned FantasianAgora(void) { return sceKernelGetProcessTimeLow(); }

/* Os UIDs das threads da engine nao sao expostos: procura uma vez pelo nome. */
static int cpu_thread(SceUID id, unsigned *us, char *nome)
{
    SceKernelThreadInfo i; memset(&i, 0, sizeof(i)); i.size = sizeof(i); if (sceKernelGetThreadInfo(id, &i) < 0) return 0;
    *us = *(unsigned *)&i.runClocks; if (nome) memcpy(nome, i.name, 32); return 1;
}
int FantasianCpu(unsigned *s)
{
    static SceUID achadas[8]; static int n = -1; int k; unsigned us; s[0] = s[1] = s[2] = 0;
    if (n < 0) {
        char nome[33]; unsigned g, i; nome[32] = 0; n = 0; achadas[0] = sceKernelGetThreadId();
        for (g = 1; g < 4 && n < 7; g++) for (i = 1; i < 0x1000 && n < 7; i += 2)
            if (cpu_thread((SceUID)(0x40000000u | g << 16 | i), &us, nome) && (strstr(nome, "GfxDeviceWorker") || strstr(nome, " Worker Thread"))) achadas[++n] = (SceUID)(0x40000000u | g << 16 | i) | (strstr(nome, "Gfx") ? 0 : (int)0x80000000);
    }
    if (n == 0) return 0;
    cpu_thread(achadas[0], &s[0], 0); for (k = 1; k <= n; k++) if (cpu_thread(achadas[k] & 0x7FFFFFFF, &us, 0)) s[achadas[k] < 0 ? 2 : 1] += us;
    return n;
}

unsigned FantasianMs(void) { return (unsigned)(sceKernelGetProcessTimeWide() / 1000); }
#include "gpu_medidor.c"
#include "cenas.c"
#include "sombras.c"
