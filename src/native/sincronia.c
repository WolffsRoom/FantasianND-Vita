/* Mutex e semaforo da engine em modo usuario.
   O player 2018.2.19f1 cria um objeto do kernel para cada Mutex/Semaphore: dois semaforos e dois mutexes por bundle aberto. No Vita (23/12/2026) o jogo
   chegou a 1.036 semaforos + 984 mutexes na tela de inicio, o kernel recusou o seguinte (o mutex do mspace de um bloco novo do sceHeap) e a engine usou o mspace nulo.
   Aqui cada objeto e so memoria; quem precisa dormir pega emprestado um semaforo do kernel de um conjunto fixo (um por thread dormindo) e devolve ao acordar.
   Entra no eboot junto com heap_pequenos.c. As chamadas e o endereco de `fila` sao resolvidos por vpk/pequenos.py. */
typedef unsigned int u32;
typedef struct No { struct No *prox; int precisa; int vaga; volatile int ok; } No;
typedef struct { volatile u32 trava; int conta; No *cab, *fim; } Sem;
typedef struct { volatile u32 trava; volatile u32 dono; u32 vezes; No *cab, *fim; u32 livre[5]; void *obra; } Mut;    /* PlatformMutex: 0x2C bytes */
#define VAGAS 96
typedef struct { volatile u32 uso[3]; volatile int id[VAGAS]; } Fila;      /* 396 bytes de .bss */
extern Fila fila;
extern int sceKernelCreateSema(const char *n, u32 attr, int ini, int max, const void *o);
extern int sceKernelWaitSema(int id, int n, u32 *t);
extern int sceKernelSignalSema(int id, int n);
extern int sceKernelDelayThread(u32 us);
extern void *malloc(u32 n);
extern void free(void *p);
#define SEMOBJ(id) ((Sem *)((u32)(id) << 2))
static inline u32 eu(void) { u32 r; __asm__ volatile("mrc p15, 0, %0, c13, c0, 3" : "=r"(r)); return r; }

static void __attribute__((noinline)) prende(volatile u32 *t)
{
    u32 n = 0;
    while (__atomic_exchange_n(t, 1, __ATOMIC_ACQUIRE)) if (++n > 100) sceKernelDelayThread(10);     /* o dono pode ter sido interrompido no mesmo nucleo */
}
static inline void solta(volatile u32 *t) { __atomic_store_n(t, 0, __ATOMIC_RELEASE); }

static int __attribute__((noinline)) pega_vaga(void)
{
    for (;;) {
        int w; for (w = 0; w < VAGAS / 32; w++) {
            u32 v = fila.uso[w];
            while (~v) {
                int b = __builtin_ctz(~v); u32 m = 1u << b; v = __atomic_fetch_or(&fila.uso[w], m, __ATOMIC_ACQUIRE);
                if (!(v & m)) {
                    int k = w * 32 + b; if (fila.id[k] > 0) return k;
                    { char nome[4]; int r; nome[0] = 'f'; nome[1] = 'n'; nome[2] = 0; r = sceKernelCreateSema(nome, 0, 0, 0x7FFFFFFF, 0); if (r > 0) { fila.id[k] = r; return k; } }
                    __atomic_fetch_and(&fila.uso[w], ~m, __ATOMIC_RELEASE); break;
                }
                v |= m;
            }
        }
        sceKernelDelayThread(500);
    }
}
static void devolve(int k) { __atomic_fetch_and(&fila.uso[k >> 5], ~(1u << (k & 31)), __ATOMIC_RELEASE); }

int fantasian_sema_cria(const char *nome, u32 attr, int ini, int max, const void *o)
{
    Sem *s = (Sem *)malloc(sizeof(Sem)); (void)nome; (void)attr; (void)max; (void)o;
    if (!s) return (int)0x80020000; s->trava = 0; s->conta = ini; s->cab = s->fim = 0; return (int)((u32)s >> 2);
}
int fantasian_sema_apaga(int id) { if (id > 0) free(SEMOBJ(id)); return 0; }

int fantasian_sema_espera(int id, int n, u32 *t)
{
    Sem *s = SEMOBJ(id); No no; int r, v; if (id <= 0) return (int)0x80020000;
    prende(&s->trava); if (!s->cab && s->conta >= n) { s->conta -= n; solta(&s->trava); return 0; } solta(&s->trava);
    if (t && *t == 0) return (int)0x80028005;       /* WAIT_TIMEOUT */
    v = pega_vaga(); no.prox = 0; no.precisa = n; no.vaga = v; no.ok = 0;
    prende(&s->trava);
    if (!s->cab && s->conta >= n) { s->conta -= n; solta(&s->trava); devolve(v); return 0; }
    if (s->fim) s->fim->prox = &no; else s->cab = &no; s->fim = &no; solta(&s->trava);
    r = sceKernelWaitSema(fila.id[v], 1, t);
    if (r < 0) {
        prende(&s->trava);
        if (!no.ok) {
            No *a = 0, *p = s->cab; while (p && p != &no) { a = p; p = p->prox; }
            if (p) { if (a) a->prox = no.prox; else s->cab = no.prox; if (s->fim == &no) s->fim = a; }
            solta(&s->trava); devolve(v); return r;
        }
        solta(&s->trava); sceKernelWaitSema(fila.id[v], 1, 0);      /* o sinal chegou junto com o tempo esgotado: consome */
    }
    devolve(v); return 0;
}

/* No fim, s nao e mais tocado depois de solta(): quem acorda pode apagar o semaforo na hora. */
int fantasian_sema_sinal(int id, int n)
{
    Sem *s = SEMOBJ(id); No *l = 0, **f = &l, *p; if (id <= 0) return (int)0x80020000;
    prende(&s->trava); s->conta += n;
    while ((p = s->cab) != 0 && s->conta >= p->precisa) { s->conta -= p->precisa; s->cab = p->prox; if (!s->cab) s->fim = 0; p->prox = 0; p->ok = 1; *f = p; f = &p->prox; }
    solta(&s->trava);
    while (l) { p = l->prox; sceKernelSignalSema(fila.id[l->vaga], 1); l = p; }
    return 0;
}
/* PreloadManager::Stop: zera a contagem e acorda quem espera. */
int fantasian_sema_cancela(int id, int conta, int *quantos)
{
    Sem *s = SEMOBJ(id); No *l, *p; int n = 0; if (id <= 0) return (int)0x80020000;
    prende(&s->trava); l = s->cab; s->cab = s->fim = 0; s->conta = conta < 0 ? 0 : conta; for (p = l; p; p = p->prox) p->ok = 1, n++; solta(&s->trava);
    while (l) { p = l->prox; sceKernelSignalSema(fila.id[l->vaga], 1); l = p; }
    if (quantos) *quantos = n; return 0;
}

Mut *fantasian_mutex_cria(Mut *m) { m->trava = 0; m->dono = 0; m->vezes = 0; m->cab = m->fim = 0; m->obra = m; return m; }
Mut *fantasian_mutex_apaga(Mut *m) { return m; }
void fantasian_mutex_prende(Mut *m)
{
    u32 quem = eu(); No no; int v = -1;
    if (m->dono == quem) { m->vezes++; return; }
    for (;;) {
        prende(&m->trava);
        if (!m->dono) { m->dono = quem; m->vezes = 1; solta(&m->trava); if (v >= 0) devolve(v); return; }
        if (v < 0) { solta(&m->trava); v = pega_vaga(); no.vaga = v; no.prox = 0; prende(&m->trava); if (!m->dono) { solta(&m->trava); continue; } no.prox = 0; if (m->fim) m->fim->prox = &no; else m->cab = &no; m->fim = &no; }
        else { no.prox = m->cab; m->cab = &no; if (!m->fim) m->fim = &no; }        /* ja esperou: volta para a frente */
        solta(&m->trava); sceKernelWaitSema(fila.id[v], 1, 0);
    }
}
void fantasian_mutex_solta(Mut *m)
{
    No *p; if (m->dono != eu() || --m->vezes) return;
    prende(&m->trava); m->dono = 0; p = m->cab; if (p) { m->cab = p->prox; if (!m->cab) m->fim = 0; } solta(&m->trava);
    if (p) sceKernelSignalSema(fila.id[p->vaga], 1);
}
int fantasian_mutex_tenta(Mut *m)
{
    u32 quem = eu(); int r = 0; if (m->dono == quem) { m->vezes++; return 1; }
    prende(&m->trava); if (!m->dono) { m->dono = quem; m->vezes = 1; r = 1; } solta(&m->trava); return r;
}
