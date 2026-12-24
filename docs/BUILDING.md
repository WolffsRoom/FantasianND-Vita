# Building

This page explains how the pieces of the port fit together. It is a technical reference for the source in this repository, not a one-click build. The scripts were written for the development machine and expect the files below.

## What you need to provide

None of these files are in the repository, and they cannot be requested here.

| Requirement | Used for |
| --- | --- |
| Your own copy of the PC version from Steam | Game assemblies, scenes and assets |
| Unity 2018.2.19f1 with PS Vita support | Engine assemblies, player and IL2CPP |
| PSP2 SDK 3.570 | Compiler, linker, shader compiler and headers |

Free tools: Python 3 with UnityPy, pyelftools and capstone, Mono with Mono.Cecil, clang, FFmpeg and Vita3K.

## Workspace

The scripts use fixed paths under `/root/w`. Use the same path or a symbolic link.

| Path | Contents |
| --- | --- |
| `dll/` | Files from `src/compat/`, `src/patcher/` and `tools/build/montar.sh`, plus the game and engine assemblies |
| `native/` | Files from `src/native/`, plus the Lua, SLua and sproto sources |
| `cpp/` | `prep.sh` and `comp.sh` from `tools/build/` |
| `conv/` | Files from `tools/convert/` |
| `gxm/` | Files from `tools/shaders/` |
| `vpk/` | Files from `tools/package/` |
| `v3k/` | Files from `tools/vita3k/` and the emulator |
| `sdk/`, `sdkw/`, `u18/`, `u18v/` | The SDK and the Unity files |

Set `FANTASIAN_PC` to the folder of the PC game before running the converters.

## Steps

1. **Assemblies.** `PatchAssembly.cs` moves the game assembly to the older engine. The compatibility classes in `src/compat/` replace what Unity 2018 does not have.
2. **Assets.** `converte_tudo.py` reads each PC bundle and writes the Unity 2018 version: scenes, prefabs, animations, textures, audio and fonts.
3. **Shaders.** `coleta.py` lists the shaders, `traduz.py` turns the DXBC code into Cg, and `compila.py` compiles it for the Vita GPU.
4. **Data files.** `dados.py` packs the converted assets into the files used in `ux0:data/FANTASIAN/`.
5. **Fast shaders.** `tools/shaders/fast/faz.py` writes cheaper versions of the heaviest pixel shaders and `empacota.py` packs them.
6. **Application.** `refaz.sh` patches the assemblies, compiles the native code, runs IL2CPP and prepares the app folder.
7. **VPK.** `montar_vpk.py --vpk <file>` creates the installation file.

## Native code

| File | Purpose |
| --- | --- |
| `fantasian_vita.c` | Entry points used by the C# side: clocks, memory, threads and profiling |
| `fantasian_slua.c`, `slua.c`, `vita_libs.c` | Lua 5.3.6 with SLua and sproto, compiled as a single object |
| `patches/lua-5.3.6.patch` | Changes to Lua: smaller values and faster garbage collection for many idle states |
| `sincronia.c` | Mutexes and semaphores that avoid kernel objects |
| `heap_pequenos.c` | Allocator for small blocks |
| `mixer.c` | Skips silent reverb and volume work in the audio mixer |
| `cenas.c` | Joins consecutive GPU scenes that draw on the same surface |
| `sombras.c` | Loads the fast shaders in place of the originals |
| `gpu_medidor.c`, `gpu_ponte.c` | GPU time measured per scene |

`tools/package/pequenos.py` places part of this code in the Unity player and redirects the calls. The offsets are for the 2018.2.19f1 release player only.

A few files of the IL2CPP runtime were also changed to use less memory and to make garbage collection faster. They belong to Unity and are not included here.

## Diagnostics on the console

Create an empty file in `ux0:data/FANTASIAN/` to turn on an option.

| File | Effect |
| --- | --- |
| `medir` | Writes frame time, CPU and GPU measurements to `log.txt` |
| `sombras_originais` | Uses the original shaders, for comparison |
| `cenas_originais` | Turns off the joined GPU scenes, for comparison |
| `semdesenho` | Skips drawing, to measure only the CPU |

## About the code

Comments and names are mostly in Portuguese.
