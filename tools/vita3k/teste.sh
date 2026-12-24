# teste.sh <seg> <arquivo de roteiro> [pasta]: roda o roteiro (Fantasian.Teste.cs) e fotografa quando o log pede
S=${3:-/tmp/teste}; mkdir -p $S; F=~/w/v3k/pref/ux0/data/FANTASIAN; cp $2 $F/teste.txt; cd ~/w/v3k; pkill -9 -f AppDir/bin/Vita3K; rm -f /tmp/v3k.log
pgrep Xvfb >/dev/null || (Xvfb :7 -screen 0 1280x760x24 +extension GLX >/dev/null 2>&1 &)
DISPLAY=:7 HOME=/root XDG_RUNTIME_DIR=/tmp SDL_AUDIODRIVER=dummy VK_ICD_FILENAMES=/usr/share/vulkan/icd.d/lvp_icd.json VK_DRIVER_FILES=/usr/share/vulkan/icd.d/lvp_icd.json timeout $1 ./squashfs-root/AppRun --frontend sdl -c cfg/config.yml -w -B Vulkan -r FNDV00001 > >(grep -av --line-buffered 'Unhandled SIGSEGV\|duplicate messages\|Unhandled access to 0x0' | stdbuf -oL head -c 200000000 > /tmp/v3k.log) 2>&1 &
V=$!; (sleep $(($1+5)); kill -9 $(pgrep -f AppDir/bin/Vita3K) 2>/dev/null) & G=$!; ( tail -n +1 -F /tmp/v3k.log 2>/dev/null --pid=$V | grep -a --line-buffered -oE "\[teste\] (foto [^ ]*|fim)" | while read -r _ a n; do [ "$a" = foto ] && { sleep 0.4; DISPLAY=:7 import -window root -crop 960x544+160+108 +repage "$S/$n.${EXT:-jpg}"; }; [ "$a" = fim ] && { sleep 2; kill -9 $(pgrep -f AppDir/bin/Vita3K); }; done ) &
[ -n "$AMOSTRA" ] && (sleep ${ESPERA_AM:-6}; ~/w/diag/amostra/am $(pgrep -f AppDir/bin/Vita3K | tail -1) ${HZ:-60} $AMOSTRA 2>/dev/null) &
wait $V; kill $G 2>/dev/null; rm -f $F/teste.txt; sleep 1; pkill -9 -f AppDir/bin/Vita3K

for f in $S/*.jpg; do m=$(convert "$f" -colorspace Gray -format "%[fx:int(1000*mean)]" info:); [ "$m" -lt 12 ] && echo "PRETA $(basename $f) $m" >> $S/pretas.txt; done; [ -f $S/pretas.txt ] && cat $S/pretas.txt
