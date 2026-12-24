.syntax unified
.globl _NID_fantasianClockSetArm________
.type _NID_fantasianClockSetArm________, %object
.set _NID_fantasianClockSetArm________, 0x74db5ae5
.globl _NID_fantasianClockSetBus________
.type _NID_fantasianClockSetBus________, %object
.set _NID_fantasianClockSetBus________, 0xb8d7b3fb
.globl _NID_fantasianClockSetGpu________
.type _NID_fantasianClockSetGpu________, %object
.set _NID_fantasianClockSetGpu________, 0x717db06c
.globl _NID_fantasianClockSetXbar_______
.type _NID_fantasianClockSetXbar_______, %object
.set _NID_fantasianClockSetXbar_______, 0xa7739dbe
.globl _NID_fantasianClockGetArm________
.type _NID_fantasianClockGetArm________, %object
.set _NID_fantasianClockGetArm________, 0xabc6f88f
.globl _NID_fantasianClockGetBus________
.type _NID_fantasianClockGetBus________, %object
.set _NID_fantasianClockGetBus________, 0x478fe6f5
.globl _NID_fantasianClockGetGpu________
.type _NID_fantasianClockGetGpu________, %object
.set _NID_fantasianClockGetGpu________, 0x1b04a1d6
.globl _NID_fantasianClockGetXbar_______
.type _NID_fantasianClockGetXbar_______, %object
.set _NID_fantasianClockGetXbar_______, 0x0a750dee
.globl _NID_ScePower
.type _NID_ScePower, %object
.set _NID_ScePower, 0x1082da7f
/* IMPORTANTE: os membros de libFantasianClock_stub.a precisam se chamar _ScePower-0001_F00_<nid>.o / _head.o / _NIDS.o.
   Com outro nome o psp2ld ignora o import em silencio (L0368) e as funcoes devolvem -1. Conferir com diag/imports.py. */
