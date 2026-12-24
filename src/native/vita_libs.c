/* Bibliotecas do Lua abertas no Vita, no lugar de linit.c, loslib.c e liolib.c.
 * io, os.execute, os.getenv, os.tmpname, os.remove, os.rename e os.exit ficam de
 * fora: nenhum dos 1.515 scripts do jogo usa io ou os, e a libc do SDK nao tem
 * system(), getenv() nem popen(). */
#define LUA_LIB
#include "lua.h"
#include "lauxlib.h"
#include "lualib.h"
#include <time.h>

static int os_clock(lua_State *L) { lua_pushnumber(L, (lua_Number)clock() / (lua_Number)CLOCKS_PER_SEC); return 1; }
static int os_time(lua_State *L) {
  luaL_argcheck(L, lua_isnoneornil(L, 1), 1, "os.time com tabela nao existe no port");
  lua_pushinteger(L, (lua_Integer)time(NULL));
  return 1;
}
static int os_difftime(lua_State *L) {
  lua_pushnumber(L, (lua_Number)(luaL_checkinteger(L, 1) - luaL_optinteger(L, 2, 0)));
  return 1;
}
static const luaL_Reg oslib[] = {
  {"clock", os_clock}, {"time", os_time}, {"difftime", os_difftime}, {NULL, NULL}
};
static int open_os(lua_State *L) { luaL_newlib(L, oslib); return 1; }

static const luaL_Reg libs[] = {
  {"_G", luaopen_base}, {LUA_LOADLIBNAME, luaopen_package}, {LUA_COLIBNAME, luaopen_coroutine},
  {LUA_TABLIBNAME, luaopen_table}, {LUA_OSLIBNAME, open_os}, {LUA_STRLIBNAME, luaopen_string},
  {LUA_MATHLIBNAME, luaopen_math}, {LUA_UTF8LIBNAME, luaopen_utf8}, {LUA_DBLIBNAME, luaopen_debug},
#if defined(LUA_COMPAT_BITLIB)
  {LUA_BITLIBNAME, luaopen_bit32},
#endif
  {NULL, NULL}
};
LUALIB_API void luaL_openlibs(lua_State *L) {
  const luaL_Reg *lib;
  for (lib = libs; lib->func; lib++) { luaL_requiref(L, lib->name, lib->func, 1); lua_pop(L, 1); }
}
