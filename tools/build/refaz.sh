# refaz.sh: DLLs + nativo + il2cpp + monta a pasta do app. Para no primeiro erro.
set -e -o pipefail; cd ~/w/dll
mcs -nologo -r:Mono.Cecil.dll PatchPlataforma.cs 2>&1 | grep -v "warning\|Compilation succeeded" || true
[ PatchPlataforma.exe -nt PatchPlataforma.cs ] || { echo "PatchPlataforma nao compilou"; exit 1; }
bash montar.sh > /tmp/montar.log 2>&1 || { tail -5 /tmp/montar.log; exit 1; }
grep -E "refs|contratos" /tmp/montar.log | tail -2
~/w/sdkw/host_tools/build/bin/psp2snc.exe -DNDEBUG -DSN_TARGET_PSP2=1 -O3 -c /root/w/native/fantasian_vita.c -o /root/w/cpp/fantasian_vita.o
(cd ~/w/native; ~/w/sdkw/host_tools/build/bin/psp2snc.exe -DNDEBUG -DSN_TARGET_PSP2=1 -Dl_signalT=int -O3 -Iinc -Ilua-5.3.6 -I. -c fantasian_slua.c -o /root/w/cpp/fantasian_slua.o > /tmp/slua.log 2>&1) || { grep -A3 error /tmp/slua.log | head; exit 1; }
clang --target=armv7a-none-eabi -mthumb -mcpu=cortex-a9 -mfloat-abi=hard -Oz -ffreestanding -fno-stack-protector -fno-unwind-tables -fno-exceptions -fno-builtin -ffixed-r9 -c /root/w/native/heap_pequenos.c -o /root/w/native/heap_pequenos.o
clang --target=armv7a-none-eabi -mthumb -mcpu=cortex-a9 -mfloat-abi=hard -Oz -ffreestanding -fno-stack-protector -fno-unwind-tables -fno-exceptions -fno-builtin -ffixed-r9 -fno-optimize-sibling-calls -c /root/w/native/sincronia.c -o /root/w/native/sincronia.o
clang --target=armv7a-none-eabi -mthumb -mcpu=cortex-a9 -mfpu=neon -mfloat-abi=hard -Os -mno-movt -ffast-math -ffreestanding -fno-stack-protector -fno-unwind-tables -fno-exceptions -fno-builtin -ffixed-r9 -fno-optimize-sibling-calls -c /root/w/native/mixer.c -o /root/w/native/mixer.o
clang --target=armv7a-none-eabi -mthumb -mcpu=cortex-a9 -mfpu=neon -mfloat-abi=hard -Os -mno-movt -ffast-math -ffreestanding -fno-stack-protector -fno-unwind-tables -fno-exceptions -fno-builtin -ffixed-r9 -fno-optimize-sibling-calls -c /root/w/native/gpu_ponte.c -o /root/w/native/gpu_ponte.o
bash ~/w/cpp/prep.sh > /tmp/prep.log 2>&1
bash ~/w/cpp/comp.sh > /tmp/comp.log 2>&1 || { grep -v "^  at" /tmp/comp.log | tail -6 | cut -c1-300; exit 1; }
python3 ~/w/diag/imports.py ~/w/cpp/native/Il2CppAssemblies.suprx > /tmp/imp.txt; grep -q 0x74db5ae5 /tmp/imp.txt || { echo "ERRO: import do ScePower ausente"; exit 1; }
cd ~/w/vpk; python3 montar_vpk.py; echo "build ok"
