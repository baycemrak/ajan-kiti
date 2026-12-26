#!/usr/bin/env python3
"""Fikir takip tablosunu denetler: boş kanca, boş biçim, bayatlamış satır, yinelenen kanca.

  python3 fikir.py fikirler.tsv
  python3 fikir.py fikirler.tsv --gun 60 --bugun 2030-06-30
  çıkış: 0 temiz · 1 bulgu var · 2 kullanım ya da girdi hatası

Tablo sekmeyle ayrılmış düz metindir (TSV); ilk satır başlıktır; `# ` (diyez + boşluk) ile başlayan ya da
yalnız `#` olan satır yorumdur ("#1 fikir" yorum değil, fikirdir):

  fikir<TAB>sütun<TAB>biçim<TAB>kanca<TAB>durum<TAB>son
  Yüzen taş<TAB>bilim<TAB>deney<TAB>Bu taş suya atılınca batmıyor.<TAB>bekliyor<TAB>2030-06-01

durum: bekliyor · yazıldı · çekildi · yayında · arşiv        son: son dokunma tarihi, YYYY-AA-GG
Başka sütun (puan, not, bağlantı) eklenebilir; betik bakmaz.

Bulgu kodları:
  KANCA     kanca boş: üç kanca sınamasından geçmemiş fikir tabloya girmez
  BICIM     biçim boş: nasıl çekileceği belli olmayan fikir yazılamaz
  ESKI      yayında ya da arşivde olmayan satıra --gun günden (başlangıç 90) uzun süredir dokunulmamış
  YINELEME  aynı kanca daha önceki bir satırda da var
  TARIH     son dokunma tarihi boş, YYYY-AA-GG değil ya da gelecekte
  DURUM     durum beş değerden biri değil

Yalnız tablonun düzenini denetler; fikrin iyi olup olmadığını söylemez (references/fikir-hatti.md).
"""
import re
import sys
from datetime import date

SUTUNLAR = ('fikir', 'sutun', 'bicim', 'kanca', 'durum', 'son')
DURUMLAR = ('bekliyor', 'yazildi', 'cekildi', 'yayinda', 'arsiv')
BITMIS = ('yayinda', 'arsiv')


def duz(s):
    """Karşılaştırma için: Türkçe küçük harf, aksansız, noktalamasız."""
    s = s.replace('I', 'ı').replace('İ', 'i').lower().translate(str.maketrans('çğıöşüâîû', 'cgiosuaiu'))
    return ' '.join(re.findall(r'\w+', s))


def oku(metin):
    """[(satır no, {sütun: değer})]. Başlık eksikse ValueError."""
    satirlar = [(no, s) for no, s in enumerate(metin.split('\n'), 1) if s.strip() and not re.match(r'\s*#(\s|$)', s)]
    if not satirlar:
        raise ValueError('tablo boş')
    baslik = [duz(h) for h in satirlar[0][1].split('\t')]
    eksik = [s for s in SUTUNLAR if s not in baslik]
    if eksik:
        raise ValueError(f'başlık satırında eksik sütun: {", ".join(eksik)} (sütunlar sekmeyle ayrılır)')
    if len(satirlar) == 1:
        raise ValueError('başlık var, fikir yok')
    cikti = []
    for no, s in satirlar[1:]:
        hucre = [h.strip() for h in s.split('\t')]
        hucre += [''] * (len(baslik) - len(hucre))  # düzenleyiciler sondaki boş sekmeyi siler
        cikti.append((no, dict(zip(baslik, hucre))))
    return cikti


def denetle(satirlar, bugun, gun=90):
    """(satır no, kod, mesaj) listesi."""
    bulgular, gorulen = [], {}
    for no, s in satirlar:
        durum = duz(s['durum'])
        if durum not in DURUMLAR:
            bulgular.append((no, 'DURUM', f'durum "{s["durum"]}": bekliyor, yazıldı, çekildi, yayında ya da arşiv olmalı'))
        if not s['bicim']:
            bulgular.append((no, 'BICIM', 'biçim boş: sütun × biçim matrisinden bir biçim seç'))
        kanca = duz(s['kanca'])
        if not kanca:
            bulgular.append((no, 'KANCA', 'kanca boş: 60 saniyede üç kanca yazılamıyorsa fikir hazır değil, tablodan çıkar'))
        elif kanca in gorulen:
            bulgular.append((no, 'YINELEME', f'aynı kanca satır {gorulen[kanca]}\'de de var: birini sil ya da açısını değiştir'))
        else:
            gorulen[kanca] = no
        try:
            son = date.fromisoformat(s['son'])
        except ValueError:
            bulgular.append((no, 'TARIH', f'son dokunma "{s["son"]}": YYYY-AA-GG olmalı'))
            continue
        if son > bugun:
            bulgular.append((no, 'TARIH', f'son dokunma {son} gelecekte'))
        elif durum not in BITMIS and (bugun - son).days > gun:
            bulgular.append((no, 'ESKI', f'{(bugun - son).days} gündür dokunulmamış (sınır {gun}): bu hafta yaz ya da tek cümle nedenle arşive al'))
    return sorted(bulgular)


def main(arg):
    if not arg or arg[0] in ('-h', '--help'):
        print(__doc__)
        return 2
    bugun, gun = date.today(), 90
    try:
        for i in range(1, len(arg), 2):
            if arg[i] == '--bugun':
                bugun = date.fromisoformat(arg[i + 1])
            elif arg[i] == '--gun':
                gun = int(arg[i + 1])
            else:
                raise ValueError(arg[i])
    except (IndexError, ValueError):
        print('HATA bayraklar: --bugun YYYY-AA-GG  --gun <sayı>', file=sys.stderr)
        return 2
    try:
        with open(arg[0], encoding='utf-8') as f:
            satirlar = oku(f.read())
    except (OSError, UnicodeDecodeError, ValueError) as e:
        print(f'HATA tablo okunamadı: {e}', file=sys.stderr)
        return 2
    bulgular = denetle(satirlar, bugun, gun)
    for no, kod, mesaj in bulgular:
        print(f'satır {no}: [{kod}] {mesaj}')
    print(f'{len(satirlar)} fikir, {len(bulgular)} bulgu')
    return 1 if bulgular else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
