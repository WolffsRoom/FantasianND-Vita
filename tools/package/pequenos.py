"""pequenos.py: poe native/heap_pequenos.o no eboot (no lugar de RakPeer::RPC) e desvia as quatro chamadas. Confere tudo antes de escrever."""
import struct
from pathlib import Path
from elftools.elf.elffile import ELFFile
CAVERNA, TAM = 0xB64FD4, 2864                      # _ZN7RakPeer3RPC..., enderecos relativos ao segmento de codigo
FN = {'sceHeapCreateHeap_': 0x8AC76C, 'sceHeapAlloc_': 0x8AD392, 'sceHeapFree_': 0x8AC95A, 'sceHeapTem_': 0x8B13F8, 'LLAlloc_': 0x8AD6CE, 'LLFree_': 0x8ACC72, 'LLRealloc_': 0x8AFA16, 'fantasian_sfx_original': 0xB2FE70, 'fantasian_limpeza_original': 0x318308, 'fantasian_hora': 0x891B52}
DESVIOS = (('fantasian_aloca', 0x8AD9BE, 0x8AD6CE), ('fantasian_libera', 0x8AD360, 0x8ACC72), ('fantasian_libera', 0x8B0D50, 0x8ACC72), ('fantasian_realoca', 0x8B1092, 0x8AFA16), ('fantasian_sfx', 0xB309BE, 0xB2FE70))


def bl(de, para, salto=False):
    v = para - (de + 4); assert v % 2 == 0 and -(1 << 24) <= v < 1 << 24
    s = (v >> 24) & 1; i1 = (v >> 23) & 1; i2 = (v >> 22) & 1; j1 = 1 - (i1 ^ s); j2 = 1 - (i2 ^ s)
    return struct.pack('<HH', 0xF000 | s << 10 | (v >> 12) & 0x3FF, (0x9000 if salto else 0xD000) | j1 << 13 | j2 << 11 | (v >> 1) & 0x7FF)


def limpar_relocacoes(b, ini, fim):
    """As relocacoes do codigo antigo apagariam o novo: viram entradas nulas."""
    h = struct.unpack_from('<16sHHIIIIIHHHHHH', b, 0xA0); n = 0
    for i in range(h[10]):
        ph = struct.unpack_from('<8I', b, 0xE0 + i * 32)
        if ph[0] != 0x60000000: continue
        p, e = ph[1] + 0x1000, ph[1] + 0x1000 + ph[4]
        while p < e:
            w, v = struct.unpack_from('<II', b, p); f = w & 15; assert f in (0, 1)
            o = struct.unpack_from('<I', b, p + 8)[0] if f == 0 else (w >> 20) | ((v & 1023) << 12); z = 12 if f == 0 else 8
            if (w >> 16) & 15 == 0:
                o2 = o + (w >> 28) * 2 if f == 0 and (w >> 20) & 255 else o
                if ini <= o < fim or ini <= o2 < fim:
                    assert f == 0 and ini <= o < fim and ini <= o2 < fim, hex(o); struct.pack_into('<III', b, p, 0, 0, ini); n += 1
            p += z
    return n


# --- sincronia.c: mutex e semaforo da engine fora do kernel ---
IMPORTA = {'sceKernelCreateSema': 0x131BFB8, 'sceKernelWaitSema': 0x131BF98, 'sceKernelSignalSema': 0x131C258, 'sceKernelDelayThread': 0x131C228, 'malloc': 0x131B978, 'free': 0x131B8F8, 'sceGxmBeginScene': 0x131A8C8, 'sceGxmEndScene': 0x131AB98, 'sceGxmDraw': 0x131AA38, 'sceGxmSetFragmentProgram': 0x131A9A8, 'sceGxmDisplayQueueAddEntry': 0x131AB18, 'sceGxmShaderPatcherRegisterProgram': 0x131A738,
           'sceGxmFinish': 0x131A638, 'sceGxmPadHeartbeat': 0x131A788, 'sceGxmReserveVertexDefaultUniformBuffer': 0x131A908, 'sceGxmReserveFragmentDefaultUniformBuffer': 0x131A868, 'sceGxmSetRegionClip': 0x131A858, 'sceGxmSetViewport': 0x131A798, 'sceGxmDisplayQueueFinish': 0x131AA28, 'sceGxmNotificationWait': 0x131A938, 'sceGxmMidSceneFlush': 0x131A748, 'sceGxmTransferCopy': 0x131A808}
CAVERNA2, TAM2 = 0xB60264, 8480                    # _ZN7RakPeer14RunUpdateCycleEv: rede da engine, nunca usada
FILA, FIM_BSS = 0x127E18, 0x128000                 # sobra da ultima pagina do .bss do eboot
TROCAS = {0x131BFB8: 'fantasian_sema_cria', 0x131C248: 'fantasian_sema_apaga', 0x131BF98: 'fantasian_sema_espera', 0x131C258: 'fantasian_sema_sinal', 0x131C038: 'fantasian_sema_cancela',
          0x8B8175: 'fantasian_mutex_cria', 0x8B81D1: 'fantasian_mutex_apaga',
          0x8B81F9: 'fantasian_mutex_prende', 0x8B820D: 'fantasian_mutex_solta', 0x8B821F: 'fantasian_mutex_tenta',
          0x318309: 'fantasian_limpeza', 0x131A8C8: 'fantasian_gx_ini', 0x131AB98: 'fantasian_gx_fim', 0x131AA38: 'fantasian_gx_desenha', 0x131A9A8: 'fantasian_gx_pixel', 0x131AB18: 'fantasian_gx_exibe', 0x131A738: 'fantasian_gx_registra',
          0x131A638: 'fantasian_gx_finish', 0x131A788: 'fantasian_gx_pulso', 0x131A908: 'fantasian_gx_resv', 0x131A868: 'fantasian_gx_resf', 0x131A858: 'fantasian_gx_corte', 0x131A798: 'fantasian_gx_visor', 0x131AA28: 'fantasian_gx_fila', 0x131A938: 'fantasian_gx_espera', 0x131A748: 'fantasian_gx_meio', 0x131A808: 'fantasian_gx_copia', 0x6EA9CB: 'fantasian_grupo'}     # mixer.c: AudioMixerFaderProcessCallback


def chama(de, para):
    """bl; para as tabelas de importacao (ARM) vira blx."""
    if para & 3 == 0 and para in IMPORTA.values():
        r = bytearray(bl(de & ~3, para)); r[3] &= 0xEF; return bytes(r)
    return bl(de, para)


def relocacoes(b):
    h = struct.unpack_from('<16sHHIIIIIHHHHHH', b, 0xA0)
    for i in range(h[10]):
        ph = struct.unpack_from('<8I', b, 0xE0 + i * 32)
        if ph[0] != 0x60000000: continue
        p, e = ph[1] + 0x1000, ph[1] + 0x1000 + ph[4]
        while p < e: w = struct.unpack_from('<I', b, p)[0]; yield p, w; p += 12 if w & 15 == 0 else 8


def aplicar(b, *objetos):
    b = bytearray(b); n = limpar_relocacoes(b, CAVERNA, CAVERNA + TAM); o = 0x1100 + CAVERNA; b[o:o + TAM] = b'\x00\xbf' * (TAM // 2)
    n += limpar_relocacoes(b, CAVERNA2, CAVERNA2 + TAM2); o = 0x1100 + CAVERNA2; b[o:o + TAM2] = b'\x00\xbf' * (TAM2 // 2)
    pos = CAVERNA + 0x20       # as referencias a __stack_chk_guard (tabela de importacao, fora destas relocacoes) reescrevem +0xA..0x12 e +0xB12..0xB1A
    meus = {}; absolutas = [(CAVERNA + 0x18, 0)]      # em +0x18 fica o endereco de `fila`, lido por FantasianVagas
    for objeto in objetos:
        e = ELFFile(open(objeto, 'rb')); t = e.get_section_by_name('.text'); c = bytearray(t.data()); pos = -(-pos // 8) * 8
        if pos >= CAVERNA and pos + len(c) > CAVERNA + 0xB10: pos = CAVERNA2 + 0x40       # a segunda caverna
        assert pos >= CAVERNA or pos + len(c) <= CAVERNA2 + TAM2 - 0x40, 'nao cabe'
        sy = e.get_section_by_name('.symtab'); aqui = {s.name: pos + (s['st_value'] & ~1) for s in sy.iter_symbols() if s.name.startswith('fantasian_') and s['st_shndx'] != 'SHN_UNDEF'}; meus.update(aqui); fn = {**FN, **IMPORTA, **aqui}
        assert not [s.name for s in e.iter_sections() if s.name.startswith(('.rodata', '.data', '.bss')) and s['sh_size']]
        for r in e.get_section_by_name('.rel.text').iter_relocations():
            q = r['r_info_type']; o = r['r_offset']; nome = sy.get_symbol(r['r_info_sym']).name
            if q == 2: assert nome == 'fila' and pos % 4 == 0 and o % 4 == 0; absolutas.append((pos + o, struct.unpack_from('<I', c, o)[0])); continue
            assert q in (10, 30) and bytes(c[o:o + 4]) == (bl(0, 0) if q == 10 else bl(0, 0, True)), (q, bytes(c[o:o + 4]).hex()); assert q == 10 or nome not in IMPORTA
            c[o:o + 4] = chama(pos + o, fn[nome]) if q == 10 else bl(pos + o, fn[nome], True)
        b[0x1100 + pos:0x1100 + pos + len(c)] = c; pos += len(c)
    # LEITURA de RenderTexture mais alta que a tela (GfxDeviceGXM::CaptureCurrentScreen): o inicio era calculado com min(altura, 544) e a copia andava a altura toda,
    # lendo antes do comeco da textura (minimapa de 1280x960: crash ao abrir o menu, 24/12/2026). Fica sempre a altura da propria superficie.
    o = 0x1100 + 0x8A88AE; assert b[o - 4:o + 2] == bytes.fromhex('40 45 00 d2 80 46'.replace(' ', '')), b[o - 4:o + 2].hex(); b[o:o + 2] = b'\x00\xbf'
    # Resources.UnloadUnusedAssets (pedido do jogo) passa a se identificar com 3 em vez de 1: ver fantasian_limpeza em mixer.c
    o = 0x1100 + 0x3FDDEC; assert b[o:o + 4] == bytes.fromhex('01200021'), b[o:o + 4].hex(); b[o] = 3
    for nome, de, era in DESVIOS:
        o = 0x1100 + de; assert bytes(b[o:o + 4]) == bl(de, era), (hex(de), bytes(b[o:o + 4]).hex(), bl(de, era).hex()); b[o:o + 4] = bl(de, meus[nome])
    if 'fantasian_sema_cria' in meus:
        ph = 0xE0 + 32; assert struct.unpack_from('<I', b, ph + 20)[0] == FILA; struct.pack_into('<I', b, ph + 20, FIM_BSS)
        rel = list(relocacoes(b)); nulas = [p for p, w in rel if w == 0 and struct.unpack_from('<II', b, p + 4) == (0, CAVERNA)]; conta = {}
        for p, w in rel:            # movw/movt que carregam o endereco antigo passam a carregar o novo; tabelas de ponteiros (tipo 2) ficam
            v = struct.unpack_from('<I', b, p + 4)[0]
            if w & 0xF00FF == 0 and (w >> 8) & 255 in (47, 48) and v in TROCAS and w:
                struct.pack_into('<I', b, p + 4, meus[TROCAS[v]] | 1); conta[v] = conta.get(v, 0) + 1
        assert set(conta) == set(TROCAS), set(TROCAS) - set(conta)
        for (o, soma), p in zip(absolutas, nulas, strict=False): struct.pack_into('<III', b, p, 1 << 4 | 2 << 8, FILA + soma, o)
        assert len(nulas) >= len(absolutas); print('sincronia: trocas', sum(conta.values()), 'ponteiros', len(absolutas))
    print('codigo proprio:', pos - CAVERNA - 0x20, 'bytes,', n, 'relocacoes antigas anuladas'); return bytes(b)
