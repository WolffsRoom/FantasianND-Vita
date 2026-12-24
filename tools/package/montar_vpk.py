"""Monta a pasta do app PS Vita e, com --vpk <arquivo>, o pacote. Estrutura conforme o player PSP2 da Unity 2018.2.19f1."""
import hashlib, shutil, struct, subprocess, sys, zipfile
from pathlib import Path
W = Path('/root/w'); OUT = W / 'psp2'; P = W / 'u18v/PlaybackEngines/PSP2Player'; TID = 'FNDV00001'; VERSAO = '0.20-beta'
sys.path.append(str(W / 'nhs/tools'))


def cache_serializado(b, tam=0x800):
    """Cada SerializedFile aberto guarda dois buffers de leitura de 64 KB; o jogo mantem centenas de bundles abertos (mais de 80 MB so nisso).
    Troca o cacheSize nas duas chamadas de InitializeRead do player 2018.2.19f1: MOVS.W R3, #0x10000 -> #0x800."""
    b = bytearray(b); assert tam == 0x800
    for va in (0x814391B8, 0x81440AFA):
        o = va - 0x81000000 + 0x1100; assert bytes(b[o:o + 4]) == bytes.fromhex('5ff48033'), hex(va); b[o:o + 4] = bytes.fromhex('5ff40063')
    # Referencias externas: cada bundle com alguma reservava um bloco fixo de 1.024 entradas (48 KB). Comeca com 4 e o proprio resize cresce ate o exato.
    for va, a, n in ((0x81E83B04, '5ff48060', '5ff00400'), (0x81E83B2C, '5ff44041', '5ff0c001')):
        o = va - 0x81000000 + 0x1100; assert bytes(b[o:o + 4]) == bytes.fromhex(a), (hex(va), bytes(b[o:o + 4]).hex()); b[o:o + 4] = bytes.fromhex(n)
    # Fila de comandos entre a thread principal e a grafica: 8 MB -> 2 MB (constante lida por CreateClientGfxDevice).
    o = 0x82531E3C - 0x81000000 + 0x1100; assert struct.unpack_from('<I', b, o)[0] == 0x800000; struct.pack_into('<I', b, o, 0x200000)
    # Cada AnimationClip abria uma arena de 4 KB e usava ~2 KB (~2.200 clipes numa cidade): comeca com 512 B; o Reserve(m_MuscleClipSize) do proprio clipe da o tamanho certo.
    for va in (0x810564E4,):
        o = va - 0x81000000 + 0x1100; assert bytes(b[o:o + 4]) == bytes.fromhex('5ff48053'), hex(va); b[o:o + 4] = bytes.fromhex('5ff40073')
    # Limite entre os heaps "Heap" e "HeapBig" da engine (16 KB): poucas alocacoes pequenas e permanentes prendiam 41 blocos de 1 MB depois de uma cidade.
    import os; o = 0x15CBF80 + 0x825D83FC - 0x825CB000; assert struct.unpack_from('<I', b, o)[0] == 0x4000; struct.pack_into('<I', b, o, int(os.environ.get('LIMITE_HEAP', '8192')))
    return bytes(b)


def sfo(e):
    e = sorted(e); k = d = t = b''
    for n, v, m in e:
        raw, f, l = (struct.pack('<I', v), 0x404, 4) if isinstance(v, int) else (v.encode() + b'\0', 0x204, len(v.encode()) + 1)
        t += struct.pack('<HHIII', len(k), f, l, m, len(d)); k += n.encode() + b'\0'; d += raw.ljust(m, b'\0')
    k = k.ljust(-(-len(k) // 4) * 4, b'\0'); o = 20 + len(t)
    return struct.pack('<4sIIII', b'\0PSF', 0x101, o, o + len(k), len(e)) + t + k + d


def sem_simbolos(b):
    """Zera as secoes depois do ultimo segmento (tabela de simbolos e depuracao): o carregador do Vita nao as le e elas pesavam ~7 MB no VPK. O tamanho do arquivo nao muda."""
    orig = b; b = bytearray(b); elf, tab = struct.unpack_from('<2Q', b, 0x40); assert b[elf:elf + 4] == b'\x7fELF' and elf == 0xA0; n = struct.unpack_from('<H', b, elf + 44)[0]
    info = struct.unpack_from('<Q', b, 0x58)[0]; segs = []
    for i in range(n):
        ph = struct.unpack_from('<8I', b, tab + i * 32); si = struct.unpack_from('<4Q', b, info + i * 32); assert ph[0] in (1, 0x60000000, 0x6FFFFF00, 0x6FFFFF01) and si[0] == ph[1] + 0x1000 and si[1] == ph[4], (i, ph, si); segs.append((si[0], si[0] + si[1]))
    fim = max(f for _, f in segs); z = len(b) - fim; assert len(segs) >= 4 and 0 <= z < len(b) // 2; b[fim:] = bytes(z)
    assert b[:fim] == orig[:fim] and all(b[i:f] == orig[i:f] for i, f in segs); print('sem simbolos: zerados', z, 'de', len(b)); return bytes(b)


def pasta():
    for n in ('libsmart.suprx', 'libface.suprx'): (OUT / 'sce_module' / n).unlink(missing_ok=True)       # camera/RA: o jogo nao usa e o Vita nem carregava
    m = OUT / 'Media'
    for a, b in ((P / 'Media/Modules/pthread.suprx', m / 'Modules/pthread.suprx'), (P / 'Media/Resources/unity default resources', m / 'Resources/unity default resources'),
                 (W / 'cpp/native/Il2CppAssemblies.suprx', m / 'Modules/il2CppAssemblies.suprx'), (W / 'cpp/native/Data/SymbolMap', m / 'SymbolMap'), (W / 'native/sombras.bin', m / 'sombras.bin'), (P / 'Tools/native_link.xml', m / 'platform_native_link.xml'),
                 *((f, m / 'Metadata' / f.name) for f in (W / 'cpp/native/Data/Metadata').iterdir()), *((f, m / 'Resources' / f.name) for f in (W / 'cpp/native/Data/Resources').iterdir()),
                 *((f, OUT / 'sce_module' / f.name) for f in (P / 'sce_module').iterdir() if f.name not in ('libsmart.suprx', 'libface.suprx')), *((W / 'sdk/target/sce_module' / n, OUT / 'sce_module' / n) for n in ('libc.suprx', 'libfios2.suprx')),
                 *((f, OUT / 'sce_sys' / f.name if f.name in ('icon0.png', 'pic0.png') else OUT / 'sce_sys/livearea/contents' / f.name) for f in (W / 'vpk/livearea').iterdir())):
        b.parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(a, b)
    (m / 'boot.config').write_text('gfx-enable-native-gfx-jobs=\nwait-for-native-debugger=0\nscripting-runtime-version=latest\nvr-enabled=0\n', newline='\n')
    (OUT / 'etc').mkdir(exist_ok=True)      # TimeZoneInfo.Local le app0:/etc/localtime; sem ele o runtime aborta (achado no NotHuman)
    (OUT / 'etc/localtime').write_bytes(b'TZif' + bytes(16) + struct.pack('>6i', 0, 0, 0, 0, 1, 4) + struct.pack('>iBB', 0, 0, 0) + b'UTC\0')
    import pequenos
    from VitaStartup import patch_startup       # reparo da thread inicial do player, do NotHuman-Vita
    (OUT / 'eboot.bin').write_bytes(pequenos.aplicar(cache_serializado(patch_startup((P / 'PSP2Player_Il2cpp.self').read_bytes(), (P / 'Media/Modules/pthread.suprx').read_bytes(), W / 'vpk/VitaStartup.o')), W / 'native/heap_pequenos.o', W / 'native/sincronia.o', W / 'native/mixer.o', W / 'native/gpu_ponte.o'))
    (OUT / 'sce_sys/param.sfo').write_bytes(sfo([('APP_VER', '00.20', 8), ('ATTRIBUTE', 0, 4), ('ATTRIBUTE2', 12, 4), ('ATTRIBUTE_MINOR', 2, 4), ('CATEGORY', 'gd', 4),
        ('CONTENT_ID', f'IV0000-{TID}_00-FANTASIANNEODIM0', 48), ('GC_RO_SIZE', 0, 4), ('GC_RW_SIZE', 0, 4), ('PARENTAL_LEVEL', 1, 4), ('PSP2_DISP_VER', '00.000', 8), ('PSP2_SYSTEM_VER', 0, 4),
        ('REGION_DENY', 0, 4), ('SAVEDATA_MAX_SIZE', 10240, 4), ('STITLE', 'FANTASIAN', 52), ('TITLE', 'FANTASIAN Neo Dimension', 128), ('TITLE_ID', TID, 12), ('VERSION', '01.00', 8)]))


def vpk(saida):
    # videos e pacotes soltos ficam em ux0:data/FANTASIAN
    fs = sorted(f for f in OUT.rglob('*') if f.is_file() and 'Media/StreamingAssets/Movie/' not in f.as_posix() and 'StandaloneWindows64' not in f.as_posix())
    with zipfile.ZipFile(saida, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for f in fs: z.writestr(zipfile.ZipInfo.from_file(f, f.relative_to(OUT).as_posix()), sem_simbolos(f.read_bytes()) if f.name in ('eboot.bin', 'il2CppAssemblies.suprx') else f.read_bytes(), zipfile.ZIP_STORED if f.suffix == '.png' else zipfile.ZIP_DEFLATED, 9)
    with zipfile.ZipFile(saida) as z: assert z.testzip() is None
    print(len(fs), 'arquivos', saida.stat().st_size, hashlib.sha256(saida.read_bytes()).hexdigest())


if __name__ == '__main__':
    pasta()
    if '--vpk' in sys.argv: vpk(Path(sys.argv[sys.argv.index('--vpk') + 1]))
