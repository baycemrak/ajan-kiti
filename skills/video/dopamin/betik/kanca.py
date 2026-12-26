#!/usr/bin/env python3
"""Kısa video kancasını katman katman denetler: görüntü, söz, ekran yazısı, ses.

  python3 kanca.py kanca.txt
  cat kanca.txt | python3 kanca.py -
  çıkış: 0 temiz · 1 bulgu var · 2 kullanım ya da girdi hatası

Girdi düz metindir; her aday bir blok, adaylar boş satırla ayrılır, `#` ile başlayan satır yorumdur:

  GORUNTU: Bardaktaki su tersine akıyor
  SOZ: Bu bardak dört yüz yıldır kimsenin elinden düşmedi.
  YAZI: Kıran olmadı
  SES: cam tınısı, sonra sessizlik
  KABUL: TARIH yıl dizinin adı          (isteğe bağlı; bulgu kodu + gerekçe; kod "TARİH", "yazı-boy" diye de yazılabilir)

Anahtarlar büyük/küçük ve Türkçe harfle de yazılabilir (Söz, Görüntü, Yazı). SES boş kalabilir.

Bulgu kodları:
  BOS       ne söz ne ekran yazısı var
  GORUNTU   ilk karede ne görüneceği yazılmamış
  SOZ-UZUN  söz --soz-ust kelimeden uzun
  YAZI-BOY  ekran yazısı --yazi-alt … --yazi-ust kelime aralığının dışında
  YINELEME  ekran yazısının kelimeleri sözde zaten var (oran ≥ --benzerlik)
  ACILIS    selam, kanal tanıtımı ya da "bu videoda / bugün … anlatacağım" girişi
  TARIH     söz tarihle başlıyor ("1943'te", "1943, Stalingrad.", "14 Mart", "Yıl 1943"). Yerle açılışı denetlemez:
            "Almanya'da" ile "Ahmet'te" kalıpla ayrılamaz; o kural references/kanca-ve-bakis.md §4'te gözle bakılır
  CEVAP     söz soru soruyor ve aynı satırda devam ediyor (cevabı veriyorsa merak kalmaz)
  KABUL     gerekçesi yazılmamış ya da bilinmeyen koda verilmiş kabul satırı

Eşikler gözlemdir, ölçülmüş kural değil: başlangıç değeridir, kanalın kendi tutma verisi başka söylüyorsa
bayrakla değiştirilir. Kalıp eşlemesidir; sıfır bulgu kancanın iyi olduğunu göstermez
(asıl sınama references/kanca-ve-bakis.md §5: sessiz izleme, gözler başka yerde).
"""
import re
import sys
from collections import namedtuple

# gözlem: başlangıç değerleri; --soz-ust, --yazi-alt, --yazi-ust, --benzerlik ile değişir
Esik = namedtuple('Esik', 'soz_ust yazi_alt yazi_ust benzerlik', defaults=(12, 2, 6, 0.6))
BAYRAK = {'--soz-ust': ('soz_ust', int), '--yazi-alt': ('yazi_alt', int), '--yazi-ust': ('yazi_ust', int), '--benzerlik': ('benzerlik', float)}

ANAHTAR = ('goruntu', 'soz', 'yazi', 'ses', 'kabul')
KODLAR = ('BOS', 'GORUNTU', 'SOZ-UZUN', 'YAZI-BOY', 'YINELEME', 'ACILIS', 'TARIH', 'CEVAP')
ACILIS = [r'^\W*selam(lar)?\b', r'merhaba(lar)?,? (arkadaşlar|sevgili|değerli|herkese|ben\b)', r'herkese merhaba', r'(kanalıma )?hoş ?geldiniz', r'bu videoda',
          r'bugün\b[^.!?]*\b(konuşacağız|konuşacağım|anlatacağım|anlatacağız|bahsedeceğ\w+|inceleyeceğ\w+|göstereceğ\w+)', r'inanamayacaksınız']
AYLAR = 'ocak|şubat|mart|nisan|mayıs|haziran|temmuz|ağustos|eylül|ekim|kasım|aralık'
# "2000 lira" tarih değildir: dört haneli sayı ancak ekle ("1943'te"), "yılında" ile ya da noktalamadan önce ("1943, Stalingrad.") yıl sayılır
# sıra sayısı tarih değildir ("1500. müşteri"): noktadan sonra küçük harfli sözcük. Ham metinde aranır (kucuk() harfi siler).
SIRA = re.compile(r"^\W*\d{4}\.\s+[a-zçğıöşü]")
TARIH = re.compile(rf"^\W*((1\d{{3}}|20\d{{2}})(['’]\w+|\s+(yıl|sene)\w*|\s*[,.:;–—])|\d{{1,2}}\s+({AYLAR})\b|(yıl|sene)\s+\d{{4}}\b)")

Katman = namedtuple('Katman', 'satir metin')


def kucuk(s):
    return s.replace('I', 'ı').replace('İ', 'i').lower()


def kelimeler(s):
    return re.findall(r"[\w'’]+", kucuk(s))


def oku(metin):
    """Adayların listesi; her aday {anahtar: Katman} ve 'kabul': [Katman]. Biçim bozuksa ValueError."""
    adaylar, aday = [], None
    for no, satir in enumerate(metin.split('\n'), 1):
        s = satir.strip()
        if s.startswith('#'):
            continue
        if not s:
            aday = None
            continue
        ad, iki, deger = s.partition(':')
        ad = kucuk(ad.strip()).translate(str.maketrans('öüı', 'oui'))
        if not iki or ad not in ANAHTAR:
            raise ValueError(f'satır {no}: "GORUNTU:", "SOZ:", "YAZI:", "SES:" ya da "KABUL:" ile başlamalı')
        if aday is None:
            aday = {'kabul': []}
            adaylar.append(aday)
        if ad == 'kabul':
            aday['kabul'].append(Katman(no, deger.strip()))
        elif ad in aday:
            raise ValueError(f'satır {no}: aynı adayda ikinci {ad.upper()} satırı (adayları boş satırla ayır)')
        else:
            aday[ad] = Katman(no, deger.strip())
    return adaylar


def ortak(a, b):
    """Ek değişse de aynı kelime: eşit ya da ilk dört harfi ortak."""
    return a == b or (len(a) >= 4 and len(b) >= 4 and a[:4] == b[:4])


def aday_bulgulari(aday, esik):
    def al(ad):
        k = aday.get(ad)
        return k if k and k.metin else None

    ilk = min(k.satir for k in list(aday.values())[1:] + aday['kabul'])
    soz, yazi = al('soz'), al('yazi')
    if not soz and not yazi:
        yield ilk, 'BOS', 'ne söz ne ekran yazısı var: kanca en az birini ister'
    if not al('goruntu'):
        yield (aday['goruntu'].satir if 'goruntu' in aday else ilk), 'GORUNTU', 'ilk karede ne görünüyor? Sesi kapalı izleyen yalnız bunu ve yazıyı alır'
    if soz:
        n = len(kelimeler(soz.metin))
        if n > esik.soz_ust:
            yield soz.satir, 'SOZ-UZUN', f'söz {n} kelime (üst sınır {esik.soz_ust}): konudan önceki her şeyi sil'
        if TARIH.search(kucuk(soz.metin)) and not SIRA.search(soz.metin):
            yield soz.satir, 'TARIH', 'söz tarihle başlıyor: insanla ya da olayla aç, tarih ekranda dursun'
        soru, _, devam = soz.metin.partition('?')
        if len(kelimeler(devam)) >= 2:
            yield soz.satir, 'CEVAP', f'sorudan sonra devam ediyor ("{devam.strip()}"): cevabı veriyorsa sil, merak kanca bitince kalsın'
    if yazi:
        yk = kelimeler(yazi.metin)
        if not esik.yazi_alt <= len(yk) <= esik.yazi_ust:
            yield yazi.satir, 'YAZI-BOY', f'ekran yazısı {len(yk)} kelime (aralık {esik.yazi_alt}–{esik.yazi_ust})'
        if soz and yk:
            sk = kelimeler(soz.metin)
            oran = sum(any(ortak(y, s) for s in sk) for y in yk) / len(yk)
            if oran >= esik.benzerlik:
                yield yazi.satir, 'YINELEME', f'ekran yazısının %{oran * 100:.0f}\'i sözde var: yazı sözü yinelemesin, tamamlasın (sayı, sonuç, bedel)'
    for k in (soz, yazi):
        if k:
            bulunan = [m.group(0) for kalip in ACILIS for m in [re.search(kalip, kucuk(k.metin))] if m]
            if bulunan:
                yield k.satir, 'ACILIS', 'boş giriş: ' + ', '.join(f'"{b}"' for b in bulunan)


def denetle(adaylar, esik):
    """(bulgular, kabul edilenler); ikisi de (aday no, satır, kod, mesaj) listesi."""
    bulgular, kabuller = [], []
    for no, aday in enumerate(adaylar, 1):
        gecerli = set()
        for k in aday['kabul']:
            kod, _, neden = k.metin.partition(' ')
            kod = kod.upper().translate(str.maketrans('İÖÜŞÇĞ', 'IOUSCG'))  # "TARİH", "görüntü", "boş"
            if kod in KODLAR and re.search(r'\w', neden):
                gecerli.add(kod)
            else:
                bulgular.append((no, k.satir, 'KABUL', 'kabul satırı "KABUL: <KOD> <neden>" biçiminde olmalı; gerekçesiz kabul sayılmaz'))
        for satir, kod, mesaj in aday_bulgulari(aday, esik):
            (kabuller if kod in gecerli else bulgular).append((no, satir, kod, mesaj))
    return sorted(bulgular), sorted(kabuller)


def main(arg):
    if not arg or arg[0] in ('-h', '--help'):
        print(__doc__)
        return 2
    deger = {}
    try:
        for i in range(1, len(arg), 2):
            ad, tur = BAYRAK[arg[i]]
            deger[ad] = tur(arg[i + 1])
    except (KeyError, IndexError, ValueError):
        print('HATA bayraklar: ' + ' '.join(f'{b} <sayı>' for b in BAYRAK), file=sys.stderr)
        return 2
    try:
        if arg[0] == '-':
            metin = sys.stdin.read()
        else:
            with open(arg[0], encoding='utf-8-sig') as f:  # -sig: BOM ilk anahtara yapışmasın
                metin = f.read()
        adaylar = oku(metin)
        if not adaylar:
            raise ValueError('hiç aday yok')
    except (OSError, UnicodeDecodeError, ValueError) as e:
        print(f'HATA kanca okunamadı: {e}', file=sys.stderr)
        return 2
    bulgular, kabuller = denetle(adaylar, Esik(**deger))
    for no, satir, kod, mesaj in bulgular:
        print(f'aday {no} satır {satir}: [{kod}] {mesaj}')
    for no, satir, kod, _ in kabuller:
        print(f'aday {no} satır {satir}: [{kod}] kabul edildi (gerekçeli)')
    print(f'{len(adaylar)} aday, {len(bulgular)} bulgu, {len(kabuller)} gerekçeli kabul')
    return 1 if bulgular else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
