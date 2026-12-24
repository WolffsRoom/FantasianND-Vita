cd ~/w/cpp; P=~/w/u18v/PlaybackEngines/PSP2Player; export SCE_PSP2_SDK_DIR=/root/w/sdkw PONTE_LOG=/tmp/ponte.log; rm -f /tmp/ponte.log; mkdir -p native cache
exec mono ~/w/u18v/il2cpp/build/il2cpp.exe --convert-to-cpp --dotnetprofile=unityjit --compile-cpp --libil2cpp-static --platform=PSP2 --architecture=ARMv7 --configuration=Release \
 --outputpath=/root/w/cpp/native/Il2CppAssemblies.suprx --cachedirectory=/root/w/cpp/cache --compiler-flags=-O2 \
 "--linker-flags=--strip-unused-data --strip-duplicates /root/w/cpp/ApplicationInfo.o /root/w/cpp/fantasian_slua.o /root/w/cpp/fantasian_vita.o /root/w/native/clock/libFantasianClock_stub.a /root/w/sdk/target/lib/libSceGxm_stub.a --wrap=psp2_get_mem --wrap=_ZN6il2cpp2os4Time23GetSystemTimeAsFileTimeEv" --plugin=$P/Tools/PSP2Il2CppPlugin.linux.dll \
 --emit-null-checks --enable-array-bounds-check $(for f in strip/*.dll; do echo --assembly=/root/w/cpp/$f; done) --generatedcppdir=/root/w/cpp/gen
