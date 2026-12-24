"""Fontes do jogo so com os caracteres que ele usa. As sete fontes do FontPack ocupam 57 MB de RAM no original."""
import io, os, re, glob, pickle, logging
from fontTools import subset
from fontTools.ttLib import TTFont
logging.getLogger('fontTools').setLevel(logging.ERROR)
CACHE = '/root/w/conv/letras.pkl'
def letras():
    if os.path.exists(CACHE): return pickle.load(open(CACHE, 'rb'))
    import UnityPy
    u = set(range(0x20, 0x7F)) | set(range(0xA0, 0x180)) | set(range(0x2010, 0x2028)) | set(range(0x2030, 0x203F)) | {0x20AC, 0x2116, 0x2122, 0x2192, 0x2190, 0x2191, 0x2193, 0x25A0, 0x25A1, 0x25B2, 0x25B3, 0x25BC, 0x25BD, 0x25CB, 0x25CF, 0x25CE, 0x2605, 0x2606, 0x266A, 0x266B, 0x2026, 0x2022}
    u |= set(range(0x3000, 0x3100)) | set(range(0xFF00, 0xFFF0))      # pontuacao CJK, kana e largura cheia
    base = '/root/w/menu/b/packA/'; n = 0
    for f in glob.glob(base + '**/*', recursive=True):
        if not os.path.isfile(f) or not re.search(r'/(asset|txt|prefab|scenes)/', f): continue
        for o in UnityPy.load(f).objects:
            if o.type.name in ('MonoBehaviour', 'TextAsset'):
                for m in re.findall(rb'(?:[\xc2-\xdf][\x80-\xbf]|[\xe2-\xe9\xef][\x80-\xbf]{2}|[\x20-\x7e\n]){4,}', o.get_raw_data()): u |= set(map(ord, m.decode('utf8', 'ignore')))
        n += 1
    u.discard(10); pickle.dump(u, open(CACHE, 'wb')); print('letras', len(u), 'de', n, 'arquivos'); return u
def reduzir(dados):
    """None quando nao compensa (fontes pequenas) ou o formato nao e SFNT simples."""
    if len(dados) < 1000000 or dados[:4] not in (b'OTTO', b'\0\1\0\0', b'true'): return None
    o = subset.Options(); o.layout_features = []; o.hinting = True; o.notdef_outline = True; o.recalc_bounds = False; o.recalc_average_width = False; o.name_IDs = ['*']; o.name_languages = ['*']; o.legacy_kern = True; o.drop_tables += ['GSUB', 'GPOS', 'BASE', 'VORG', 'vhea', 'vmtx', 'DSIG']; o.prune_unicode_ranges = False; o.ignore_missing_unicodes = True
    f = TTFont(io.BytesIO(dados), recalcBBoxes=False, recalcTimestamp=False); s = subset.Subsetter(o); s.populate(unicodes=letras()); s.subset(f)
    b = io.BytesIO(); f.save(b); return b.getvalue()
