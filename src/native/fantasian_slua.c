/* Lua 5.3.6 + SLua + sproto em um objeto so, para ligar dentro do modulo IL2CPP. Em lua-5.3.6 mudaram o empacotamento de TValue
 * e Node e o suporte a varios estados na mesma VM (procure FANTASIAN); ficam de fora linit.c, loslib.c e liolib.c, substituidos por vita_libs.c. */
/* Sem LUA_COMPAT_*: a slua.dll do jogo tambem nao tem bit32, math.pow nem math.log10. */
#include <stdlib.h>
#include <stdio.h>
#include <string.h>
#if defined(SN_TARGET_PSP2)
#define getenv(nome) ((char *)NULL)   /* LUA_PATH; a libc do Vita nao tem ambiente */
#define lua_getlocaledecpoint() ('.')     /* nem locale */
#endif
#define LUA_CORE
#define LUAI_GCPAUSE 150     /* o jogo mantem dezenas de estados parados: coleta antes de dobrar de tamanho */
#define LUA_LIB
#define ltable_c
#define lvm_c
#include "luaconf.h"
#undef LUAI_FUNC
#undef LUAI_DDEC
#undef LUAI_DDEF
#define LUAI_FUNC static
#define LUAI_DDEC static
#define LUAI_DDEF static
#include "lzio.c"
#include "lctype.c"
#include "lopcodes.c"
#include "lobject.h"
#include "lfunc.h"
#include "lmem.c"
#include "lundump.c"
#include "ldump.c"
/* O jogo cria um estado por roteiro. Aqui todos sao threads de uma VM so, cada um com registro, globais e metatables proprios:
 * strings, bytecode e funcoes ficam uma vez na memoria. luaL_newstate e lua_close (mais abaixo) criam e soltam esses estados. */
static lua_State *abertos[64]; static unsigned proximo_id; static int fechados;
#define lua_close lua_close_vm
#include "lstate.c"
#undef lua_close
lua_State *luaE_aberto (unsigned int id) { lua_State *a; if (!id) return NULL; for (a = abertos[id & 63]; a && a->id != id; a = a->prox_aberto) ; return a; }
/* O jogo cria um lua_State por roteiro (mais de 50 numa cidade), cada um com os mesmos modulos. compartilhar() roda depois de
 * cada carga: tira a informacao de depuracao dos prototipos e guarda bytecode e descritores de upvalue uma vez so para todos os estados. */
typedef struct Comum { struct Comum *prox; unsigned hash; int refs; size_t tam; } Comum;
static Comum *comuns[2048]; static size_t comuns_bytes, comuns_poupados;
static LocVar marca_comum;
/* a tabela e de todos os estados, e um estado pode ser fechado pelo finalizador do C# em outra thread */
#if defined(SN_TARGET_PSP2)
#include <kernel.h>
#include <sce_atomic.h>
static volatile int comuns_trava;
static void comuns_travar (void) { while (sceAtomicCompareAndSwap32AcqRel(&comuns_trava, 0, 1) != 0) sceKernelDelayThread(50); }
static void comuns_abrir (void) { sceAtomicStore32Release(&comuns_trava, 0); }
#else
static void comuns_travar (void) {}
static void comuns_abrir (void) {}
#endif
static void *comum_pegar (const void *d, size_t n) {
  const unsigned *w = (const unsigned *)d; unsigned h = (unsigned)n; size_t i; Comum *c;
  for (i = 0; i < n / 4; i++) h = (h ^ w[i]) * 16777619u + (h >> 15);
  comuns_travar();
  for (c = comuns[h & 2047]; c; c = c->prox)
    if (c->hash == h && c->tam == n && memcmp(c + 1, d, n) == 0) { c->refs++; comuns_poupados += n; break; }
  if (!c && (c = (Comum *)malloc(sizeof(Comum) + n)) != NULL) {
    c->prox = comuns[h & 2047]; c->hash = h; c->refs = 1; c->tam = n; memcpy(c + 1, d, n); comuns[h & 2047] = c; comuns_bytes += n;
  }
  comuns_abrir(); return c ? c + 1 : NULL;
}
static void comum_soltar (void *d) {
  Comum *c = (Comum *)d - 1, **p; comuns_travar();
  if (--c->refs) { comuns_poupados -= c->tam; comuns_abrir(); return; }
  for (p = &comuns[c->hash & 2047]; *p != c; p = &(*p)->prox) ;
  *p = c->prox; comuns_bytes -= c->tam; comuns_abrir(); free(c);
}
static void compartilhar (lua_State *L, Proto *f) {
  int i; void *c, *u = NULL;
  for (i = 0; i < f->sizep; i++) compartilhar(L, f->p[i]);
  if (f->locvars == &marca_comum) return;
  for (i = 0; i < f->sizeupvalues; i++) f->upvalues[i].name = NULL;
  c = comum_pegar(f->code, f->sizecode * sizeof(Instruction)); if (!c) return;
  if (f->sizeupvalues) {
    Upvaldesc *t = f->upvalues; unsigned char *z = (unsigned char *)t;
    for (i = 0; i < f->sizeupvalues; i++) { lu_byte a = t[i].instack, b = t[i].idx; memset(z + i * sizeof(*t), 0, sizeof(*t)); t[i].instack = a; t[i].idx = b; }
    u = comum_pegar(t, f->sizeupvalues * sizeof(Upvaldesc)); if (!u) { comum_soltar(c); return; }
  }
  luaM_freearray(L, f->code, f->sizecode); f->code = (Instruction *)c;
  luaM_freearray(L, f->upvalues, f->sizeupvalues); f->upvalues = (Upvaldesc *)u;
  luaM_freearray(L, f->lineinfo, f->sizelineinfo); f->lineinfo = NULL; f->sizelineinfo = 0;
  luaM_freearray(L, f->locvars, f->sizelocvars); f->locvars = &marca_comum; f->sizelocvars = 0;
}
static void proto_liberar (lua_State *L, Proto *f) {
  if (f->locvars == &marca_comum) {
    comum_soltar(f->code); if (f->upvalues) comum_soltar(f->upvalues);
    f->code = NULL; f->sizecode = 0; f->upvalues = NULL; f->sizeupvalues = 0; f->locvars = NULL;
  }
  luaF_freeproto(L, f);
}
#define luaF_freeproto proto_liberar
#include "lgc.c"
#undef luaF_freeproto
#include "llex.c"
#include "lcode.c"
#include "lparser.c"
#include "ldebug.c"
#include "lfunc.c"
#include "lobject.c"
#include "ltm.c"
#include "lstring.c"
#include "ltable.c"
#define luaF_initupvals(L, cl) (compartilhar(L, (cl)->p), luaF_initupvals(L, cl))
#include "ldo.c"
#undef luaF_initupvals
#include "lvm.c"
#include "lapi.c"
#define luaL_newstate luaL_newstate_vm
#define luaL_loadbufferx luaL_loadbufferx_vm
#include "lauxlib.c"
#undef luaL_newstate
#undef luaL_loadbufferx
#if defined(SN_TARGET_PSP2)
extern int sceClibPrintf(const char *, ...);
#else
#define sceClibPrintf printf
#endif
static lua_State *raiz; static Table *t_estados, *t_trechos, *t_funcoes;
static Table *tabela_raiz (void) { Table *t; lua_newtable(raiz); t = hvalue(raiz->top - 1); lua_rawsetp(raiz, LUA_REGISTRYINDEX, t); return t; }
LUALIB_API lua_State *luaL_newstate (void) {
  lua_State *L;
  if (!raiz) { if (!(raiz = luaL_newstate_vm())) return NULL; t_estados = tabela_raiz(); t_trechos = tabela_raiz(); t_funcoes = tabela_raiz(); }
  if (fechados >= 8) { fechados = 0; lua_gc(raiz, LUA_GCCOLLECT, 0); }    /* troca de mapa: devolve a memoria dos roteiros que sairam */
  lua_rawgetp(raiz, LUA_REGISTRYINDEX, t_estados); L = lua_newthread(raiz); lua_pushvalue(raiz, -1); lua_rawsetp(raiz, -3, L);
  lua_createtable(raiz, 2, 8); lua_pushvalue(raiz, -2); lua_rawseti(raiz, -2, LUA_RIDX_MAINTHREAD); lua_newtable(raiz); lua_rawseti(raiz, -2, LUA_RIDX_GLOBALS);
  L->principal = L; setobj(raiz, &L->l_registry, raiz->top - 1); if (!++proximo_id) proximo_id = 1; L->id = proximo_id;
  L->prox_aberto = abertos[L->id & 63]; abertos[L->id & 63] = L; lua_settop(raiz, 0); return L;
}
LUA_API void lua_close (lua_State *L) {
  lua_State **p; L = L->principal; if (!L->id) return;
  for (p = &abertos[L->id & 63]; *p != L; p = &(*p)->prox_aberto) ;
  *p = L->prox_aberto; L->id = 0; fechados++; lua_settop(L, 0); setnilvalue(&L->l_registry); memset(L->mts, 0, sizeof(L->mts));
  lua_rawgetp(raiz, LUA_REGISTRYINDEX, t_estados); lua_pushnil(raiz); lua_rawsetp(raiz, -2, L); lua_settop(raiz, 0);
}
/* Modulos comuns: na segunda vez que o mesmo trecho aparece, o prototipo compilado fica guardado e serve a todos os estados. */
typedef struct { unsigned a, b; size_t n; } Trecho;
static Trecho vistos[256], guardados[96]; static int i_visto, i_guardado;
LUALIB_API int luaL_loadbufferx (lua_State *L, const char *buff, size_t size, const char *name, const char *mode) {
  Trecho t; size_t i; int g, v, r; const char *c;
  if (size < 512 || !raiz) return luaL_loadbufferx_vm(L, buff, size, name, mode);
  t.a = 2166136261u; t.b = (unsigned)size * 2654435761u; t.n = size;
  for (i = 0; i < size; i++) { t.a = (t.a ^ (unsigned char)buff[i]) * 16777619u; t.b = ((t.b << 5) | (t.b >> 27)) ^ ((unsigned char)buff[i] * 40503u); }
  for (c = name; c && *c; c++) { t.a = (t.a ^ (unsigned char)*c) * 16777619u; t.b = ((t.b << 5) | (t.b >> 27)) ^ ((unsigned char)*c * 40503u); }
  for (g = 0; g < 96; g++) if (guardados[g].n == size && guardados[g].a == t.a && guardados[g].b == t.b) {
    const TValue *o = luaH_getint(t_trechos, g + 1); LClosure *n; Proto *p; if (!ttisLclosure(o)) break; p = clLvalue(o)->p;
    n = luaF_newLclosure(L, p->sizeupvalues); setclLvalue(L, L->top, n); api_incr_top(L); n->p = p; luaF_initupvals(L, n);
    if (n->nupvalues >= 1) { const TValue *gt = luaH_getint(hvalue(&L->l_registry), LUA_RIDX_GLOBALS); setobj(L, n->upvals[0]->v, gt); luaC_upvalbarrier(L, n->upvals[0]); }
    return LUA_OK;
  }
  r = luaL_loadbufferx_vm(L, buff, size, name, mode); if (r != LUA_OK) return r;
  for (v = 0; v < 256; v++) if (vistos[v].n == size && vistos[v].a == t.a && vistos[v].b == t.b) {
    LClosure *n; Proto *p = clLvalue(L->top - 1)->p; lua_rawgetp(raiz, LUA_REGISTRYINDEX, t_trechos);
    n = luaF_newLclosure(raiz, 0); setclLvalue(raiz, raiz->top, n); api_incr_top(raiz); n->p = p; luaC_objbarrier(raiz, n, p);
    lua_rawseti(raiz, -2, i_guardado + 1); lua_settop(raiz, 0); guardados[i_guardado] = t; i_guardado = (i_guardado + 1) % 96; vistos[v].n = 0; return r;
  }
  vistos[i_visto] = t; i_visto = (i_visto + 1) & 255; return r;
}
/* pushcsfunction: a funcao que embrulha cada metodo do C# (check e cs_func) nao depende do estado; fica uma por metodo. */
LUA_API void FantasianFuncaoCS (lua_State *L, lua_CFunction f, int ref) {
  TValue k; const TValue *o; union { lua_CFunction f; void *p; } u; u.f = f; setpvalue(&k, u.p);
  o = luaH_get(t_funcoes, &k); if (!ttisnil(o)) { setobj2s(L, L->top, o); api_incr_top(L); return; }
  lua_rawgeti(L, LUA_REGISTRYINDEX, ref); lua_pushcfunction(L, f); lua_call(L, 1, 1);
  if (ttisLclosure(L->top - 1)) { TValue *s = luaH_set(L, t_funcoes, &k); setobj2t(L, s, L->top - 1); luaC_barrierback(L, t_funcoes, L->top - 1); }
}
#include "lbaselib.c"
#include "lcorolib.c"
#include "ldblib.c"
#include "lmathlib.c"
#include "lstrlib.c"
#include "ltablib.c"
#include "lutf8lib.c"
#include "lbitlib.c"
#include "loadlib.c"
#include "vita_libs.c"

#define luai_unlikely(x) (x)   /* sproto espera o Lua 5.4 */
#include "sproto/sproto.c"
#include "sproto/lsproto.c"

#undef getmetatable
#undef setmetatable
#define getmetatable slua_getmetatable
#define setmetatable slua_setmetatable
#include "slua.c"

/* Molde: LuaSvr.doBind registra ~60 tipos (1.800 funcoes, uns 150 KB de tabelas) em cada estado, e uma cidade abre 45. O primeiro estado
 * serve de molde: guarda o que o doBind acrescentou ao registro e aos globais, e os seguintes recebem referencias as mesmas tabelas, que
 * ninguem altera depois. Se algo nao bater, devolve 0 e o estado passa pelo registro normal. */
static Table *m_antes, *m_onde, *m_lista; static int m_fase;     /* 0 vazio, 1 gravando, 2 pronto, -1 desistiu */
#define M_PUSH(L, t) { sethvalue(L, L->top, t); api_incr_top(L); }
static void m_foto (lua_State *L, int nivel) {      /* tabela no topo, caminho logo abaixo; tira a tabela */
  int t = lua_gettop(L), i, n;
  M_PUSH(L, m_antes); lua_pushvalue(L, t); lua_rawget(L, -2); if (!lua_isnil(L, -1)) { lua_settop(L, t - 1); return; } lua_settop(L, t);
  luaL_checkstack(L, 20, "molde");
  lua_newtable(L); lua_pushnil(L); while (lua_next(L, t)) { lua_pushvalue(L, -2); lua_insert(L, -2); lua_rawset(L, t + 1); }
  M_PUSH(L, m_antes); lua_pushvalue(L, t); lua_pushvalue(L, t + 1); lua_rawset(L, -3); lua_pop(L, 1);
  M_PUSH(L, m_onde); lua_pushvalue(L, t); lua_pushvalue(L, t - 1); lua_rawset(L, -3); lua_pop(L, 1);
  if (nivel < 4) {
    lua_pushnil(L);
    while (lua_next(L, t + 1)) {
      if (lua_istable(L, -1)) {
        n = (int)lua_rawlen(L, t - 1); lua_createtable(L, n + 1, 0); for (i = 1; i <= n; i++) { lua_rawgeti(L, t - 1, i); lua_rawseti(L, -2, i); }
        lua_pushvalue(L, t + 2); lua_rawseti(L, -2, n + 1); lua_insert(L, -2); m_foto(L, nivel + 1);
      }
      lua_settop(L, t + 2);
    }
  }
  lua_settop(L, t - 1);
}
static int m_ir (lua_State *L, int caminho) {       /* empilha a tabela do caminho no estado L (ou nada) */
  int i, n = (int)lua_rawlen(L, caminho); lua_rawgeti(L, caminho, 1);
  if (lua_tointeger(L, -1) == 1) lua_pushvalue(L, LUA_REGISTRYINDEX); else lua_pushglobaltable(L); lua_remove(L, -2);
  for (i = 2; i <= n; i++) { lua_rawgeti(L, caminho, i); lua_rawget(L, -2); lua_remove(L, -2); if (!lua_istable(L, -1)) { lua_pop(L, 1); return 0; } }
  return 1;
}
LUA_API int FantasianMolde (lua_State *L, int gravar) {
  int t = lua_gettop(L), i, n, passo; if (!raiz || m_fase < 0) return 0; luaL_checkstack(L, 40, "molde");
  if (!gravar && m_fase == 0) {
    m_antes = tabela_raiz(); m_onde = tabela_raiz(); m_lista = tabela_raiz(); lua_settop(raiz, 0);
    lua_createtable(L, 1, 0); lua_pushinteger(L, 1); lua_rawseti(L, -2, 1); lua_pushvalue(L, LUA_REGISTRYINDEX); m_foto(L, 0); lua_settop(L, t);
    lua_createtable(L, 1, 0); lua_pushinteger(L, 2); lua_rawseti(L, -2, 1); lua_pushglobaltable(L); m_foto(L, 0); lua_settop(L, t);
    m_fase = 1; return 0;
  }
  if (gravar && m_fase == 1) {
    n = 0; M_PUSH(L, m_antes); lua_pushnil(L);
    while (lua_next(L, t + 1)) {                                     /* t+2 tabela, t+3 copia de antes */
      lua_pushnil(L);
      while (lua_next(L, t + 2)) {                                   /* t+4 chave, t+5 valor */
        lua_pushvalue(L, t + 4); lua_rawget(L, t + 3);
        if (!lua_rawequal(L, -1, t + 5)) {
          lua_createtable(L, 4, 0); M_PUSH(L, m_onde); lua_pushvalue(L, t + 2); lua_rawget(L, -2); lua_remove(L, -2); lua_rawseti(L, -2, 1);
          lua_pushvalue(L, t + 4); lua_rawseti(L, -2, 2); lua_pushvalue(L, t + 5); lua_rawseti(L, -2, 3);
          if (lua_istable(L, t + 5)) { M_PUSH(L, m_onde); lua_pushvalue(L, t + 5); lua_rawget(L, -2); lua_remove(L, -2); lua_rawseti(L, -2, 4); }   /* ja existia: vale a do proprio estado */
          M_PUSH(L, m_lista); lua_insert(L, -2); lua_rawseti(L, -2, ++n);
        }
        lua_settop(L, t + 4);
      }
      lua_settop(L, t + 2);
    }
    lua_settop(L, t); lua_pushnil(raiz); lua_rawsetp(raiz, LUA_REGISTRYINDEX, m_antes); lua_pushnil(raiz); lua_rawsetp(raiz, LUA_REGISTRYINDEX, m_onde); m_antes = m_onde = NULL;
    m_fase = 2; sceClibPrintf("[FANTASIAN] [lua] molde com %d entradas, vm %u KB\n", n, (unsigned)(gettotalbytes(G(raiz)) >> 10)); return 0;
  }
  if (gravar || m_fase != 2) return 0;
  M_PUSH(L, m_lista); n = (int)lua_rawlen(L, t + 1);
  for (passo = 0; passo < 2; passo++)                                /* primeiro confere tudo, depois grava */
    for (i = 1; i <= n; i++) {
      lua_settop(L, t + 1); lua_rawgeti(L, t + 1, i); lua_rawgeti(L, t + 2, 1);
      if (!m_ir(L, t + 3)) { lua_settop(L, t); return 0; }
      lua_rawgeti(L, t + 2, 2);                                      /* t+4 tabela, t+5 chave */
      if (!passo) { if (lua_type(L, t + 5) == LUA_TNUMBER && lua_tointeger(L, t + 5) != 0) { lua_rawget(L, t + 4); if (!lua_isnil(L, -1)) { lua_settop(L, t); return 0; } } continue; }
      lua_rawgeti(L, t + 2, 4); if (lua_istable(L, -1)) { if (!m_ir(L, t + 6)) lua_pushnil(L); } else lua_rawgeti(L, t + 2, 3);
      lua_replace(L, t + 6); lua_settop(L, t + 6); lua_rawset(L, t + 4);
    }
  lua_settop(L, t); return 1;
}
