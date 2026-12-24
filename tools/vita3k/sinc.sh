# app como sai no VPK (sem bundles soltos) + dados em ux0:data
A=~/w/v3k/pref/ux0/app/FNDV00001; rm -rf $A; mkdir -p $A/Media/StreamingAssets; cd ~/w/psp2
for f in * ; do [ $f != Media ] && cp -al $f $A/; done; for f in Media/*; do [ $f != Media/StreamingAssets ] && cp -al $f $A/Media/; done
for f in Media/StreamingAssets/*; do case $(basename $f) in StandaloneWindows64|Movie) ;; *) cp -al $f $A/Media/StreamingAssets/;; esac; done
F=~/w/v3k/pref/ux0/data/FANTASIAN; rm -f $F/dados* $F/memoria.bin; ln ~/w/dados/* $F/; rm -rf $F/Movie; cp -al ~/w/dados_movie $F/Movie
# So no emulador: sceGxmMidSceneFlush do Vita3K grava a notificacao na hora e uma cena anterior, ainda na fila, a sobrescreve; a espera nunca acaba. Ali a espera tem prazo (mixer.c).
python3 - <<'P'
import os,sys,struct
sys.path.insert(0,'/root/w/vpk'); os.chdir('/root/w/vpk'); import pequenos as q
from elftools.elf.elffile import ELFFile
p='/root/w/v3k/pref/ux0/app/FNDV00001/eboot.bin'; b=bytearray(open('/root/w/psp2/eboot.bin','rb').read())
e=ELFFile(open('/root/w/native/mixer.o','rb')); t=e.get_section_by_name('.text').data(); sy=e.get_section_by_name('.symtab').get_symbol_by_name('fantasian_espera_emulador')[0]; o=sy['st_value']&~1
k=t[:0x20]; a=b.find(k,0x1100+q.CAVERNA,0x1100+q.CAVERNA+q.TAM); assert a>0; alvo=(a-0x1100+o)|1; n=0
e=ELFFile(open('/root/w/native/gpu_ponte.o','rb')); t=e.get_section_by_name('.text').data(); o=e.get_section_by_name('.symtab').get_symbol_by_name('fantasian_gx_espera')[0]['st_value']&~1
k=t[:0x10]; a=b.find(k,0x1100+q.CAVERNA2,0x1100+q.CAVERNA2+q.TAM2); a=a if a>0 else b.find(k,0x1100+q.CAVERNA,0x1100+q.CAVERNA+q.TAM); assert a>0; velho=(a-0x1100+o)|1
for r,w in q.relocacoes(b):
    v=struct.unpack_from('<I',b,r+4)[0]
    if w & 0xF00FF == 0 and (w >> 8) & 255 in (47, 48) and v==velho and w: struct.pack_into('<I',b,r+4,alvo); n+=1
assert n>=1,n; os.remove(p); open(p,'wb').write(b); print('emulador: esperas trocadas',n)
P
rm -rf ~/w/v3k/pref/ux0/data/FANTASIAN/idiomas; cp -r /root/w_idiomas/idiomas ~/w/v3k/pref/ux0/data/FANTASIAN/idiomas
