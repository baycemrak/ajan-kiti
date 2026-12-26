#!/usr/bin/env python3
"""Türkçe metinde yapay izleri sayar: kalıp söz, rapor dili, düz ritim, üçleme.

  python3 yapay_iz.py metin.md            # satır numarasıyla izler + 100 kelimede iz
  python3 yapay_iz.py metin.md --esik 3   # 100 kelimede 3'ten çok iz varsa çıkış 1
  cat metin.txt | python3 yapay_iz.py -
  çıkış: 0 · 1 eşik aşıldı · 2 kullanım ya da girdi hatası

İşaret verir, hüküm vermez: liste references/turkce-yapay-izler.md'dendir, cümle izle daha iyiyse kalır.
Sıfır iz metnin iyi olduğunu göstermez; yalnız bilinen kalıpların olmadığını gösterir.
Düz ritim paragraf içinde sayılır: aynı ekle (-mış, -dır, -dı, -yor) biten üç cümle. Anlatının olağan zamanı -dı
yalnız üç cümlenin boyu da yakınsa ya da beş cümle art arda gelirse sayılır.
"""
import re
import sys

# "-mekte/-makta" yalnız yüklemken rapor dilidir: -dır eki, ek-fiil ya da cümle sonu. "Yemekte konuştuk",
# "konuşmakta zorlandı" gündelik dildir; -mek/-mak ile biten adlar (yemek, ekmek, parmak…) hiç sayılmaz.
MEKTE_AD = r'\b(?!(?:yemek|ekmek|emek|çakmak|parmak|ırmak|kaymak|damak|yamak|tokmak)t[ae])'
KALIPLAR = {
    'karşıtlık kalıbı': [r'(sadece|yalnızca|yalnız) [^.!?\n]{1,60}? değil,? aynı zamanda', r'\bbu,? bir [^.!?\n]{1,40}? değil,? bir\b',
                         r'\bmesele [^.!?\n]{1,30}? değil\b'],
    'çeviri kokusu': [r'günün sonunda', r'bir adım geri at', r'oyunun kurallarını değiştir', r'\btarafından\b', r'buzdağının görünen',
                      r'söylemek gerekirse', r'şunu belirtmek gerekir', r'altını çizmek gerek'],
    'rapor dili': [r'gerçekleştiril\w*', r'söz konusu', r'bağlamında', r'önem arz ed\w*', r'\w+m[ae]kt[ae](dir|dır)(lar|ler)?\b',
                   MEKTE_AD + r'\w+m[ae]kt[ae]y(dı|di|mış|miş|ım|im|ız|iz)\w*', MEKTE_AD + r'\w+m[ae]kt[ae](?=["”’)]*[.!?…;:])', r'kapsamında',
                   r'doğrultusunda', r'nezdinde'],
    'boş giriş': [r'^\W*günümüzde\b', r'hiç düşündünüz mü', r'gelin,? (birlikte|beraber) ', r'işte tam (da )?bu noktada', r'^\W*bilindiği (gibi|üzere)'],
    'boş kapanış': [r'belki de asıl soru', r'kim bilir', r'tarih bize gösteriyor ki', r'sonuç olarak', r'özetle(mek gerekirse)?\b', r'unutmayalım ki'],
    'önem şişirme': [r'dönüm noktası', r'tarihin akışını', r'çığır aç\w*', r'devrim niteliğinde', r'her şeyi değiştir\w*', r'eşi benzeri görülmemiş'],
    'kaçak iddia': [r'denilebilir ki', r'bir bakıma', r'bir anlamda', r'adeta\b', r'âdeta\b', r'bir nevi'],
    'ödünç otorite': [r'uzmanlara göre', r'araştırmalar gösteriyor', r'bilim insanları(na göre| diyor)', r'pek çok kişiye göre'],
    'süs mecazı': [r'\byolcul\w*', r'\bmozai\w*', r'ilmek ilmek', r'\bdokun(uyor|an|du)\b', r'kapı arala\w*', r'ışık tut\w*'],
}
UCLEME = r'\b[^\W\d]{3,}, [^\W\d]{3,} ve [^\W\d]{3,}\b'
EKLER = (('-mış', r'm[ıiuü]ş(tı|ti|tu|tü|tır|tir)?$'), ('-dır', r'[dt][ıiuü]r(lar|ler)?$'),
         ('-dı', r'[dt][ıiuü](k|m|n|lar|ler)?$'), ('-yor', r'yor(du|lar)?$'))
# shortcut: çekim çözümlemesi yok, -dı gibi biten yaygın ad, sayı ve belirteçler elle dışlanır ("ceketi" gibi iyelikli
# adlar yakalanmaz); üç ad cümlesi art arda yanlış alarm verirse listeyi büyüt.
EK_DEGIL = frozenset('kedi kediler altı yedi şimdi kendi hadi haydi artık kadın altın mantık ordu'.split())
# -dı Türkçe anlatının olağan zamanıdır: üç cümle ancak boyları da yakınsa (fark en çok BOY_FARKI kelime) tekdüzedir;
# boy değişiyorsa ANLATI_ESIGI cümle art arda gelince sayılır.
BOY_FARKI, ANLATI_ESIGI = 2, 5


def kucuk(s):
    return s.replace('I', 'ı').replace('İ', 'i').lower()


def cumleler(metin):
    """Paragraf paragraf (satır no, cümle) listeleri; başlık, tablo ve kod satırı atlanır ve boş satır gibi paragrafı böler."""
    cikti, kod = [[]], False
    for no, satir in enumerate(metin.split('\n'), 1):
        if satir.strip().startswith('```'):
            kod = not kod
        if kod or not satir.strip() or satir.lstrip().startswith(('#', '|', '>', '```')):
            cikti.append([])
            continue
        for c in re.split(r'(?<=[.!?…])\s+', satir.strip()):
            if len(c.split()) >= 2:
                cikti[-1].append((no, c))
    return [p for p in cikti if p]


def ek(cumle):
    son = re.sub(r'[^\wçğıöşü]', '', kucuk(cumle.split()[-1]))
    if son in EK_DEGIL or son.isdigit():
        return None
    return next((ad for ad, k in EKLER if re.search(k, son)), None)


def tara(metin):
    izler = []
    for no, satir in enumerate(metin.split('\n'), 1):
        k = kucuk(satir)
        for tur, liste in KALIPLAR.items():
            for kalip in liste:
                izler += [(no, tur, m.group(0).strip()) for m in re.finditer(kalip, k)]
        izler += [(no, 'üçleme (gerçekten üç şey mi?)', m.group(0)) for m in re.finditer(UCLEME, k)]
    for c in cumleler(metin):
        boylar, ekler = [len(x[1].split()) for x in c], [ek(x[1]) for x in c]
        for i in range(len(c) - 2):
            boy = boylar[i:i + 3]
            if min(boy) >= 5 and max(boy) - min(boy) <= 1 and (i == 0 or abs(boylar[i - 1] - boy[0]) > 1 or boylar[i - 1] < 5):
                izler.append((c[i][0], 'düz ritim', f'art arda üç cümle {boy[0]}–{boy[2]} kelime'))
        i = 0
        while i < len(c):  # aynı ekle biten her dizi bir kez, ilk cümlesinin satırında
            n = 1
            while i + n < len(c) and ekler[i + n] == ekler[i]:
                n += 1
            yakin = any(max(boylar[j:j + 3]) - min(boylar[j:j + 3]) <= BOY_FARKI for j in range(i, i + n - 2))
            if ekler[i] and n >= 3 and (ekler[i] != '-dı' or yakin or n >= ANLATI_ESIGI):
                izler.append((c[i][0], 'düz ritim', f"art arda {'üç' if n == 3 else n} cümle {ekler[i]} ile bitiyor"))
            i += n
    return sorted(izler), len(re.findall(r'\w+', metin))


def main(arg):
    if not arg or arg[0] in ('-h', '--help'):
        print(__doc__)
        return 2
    try:
        esik = float(arg[arg.index('--esik') + 1]) if '--esik' in arg else None
    except (IndexError, ValueError):
        print('HATA --esik bir sayı ister (100 kelimede iz)', file=sys.stderr)
        return 2
    try:
        if arg[0] == '-':
            metin = sys.stdin.read()
        else:
            with open(arg[0], encoding='utf-8') as f:
                metin = f.read()
    except (OSError, UnicodeDecodeError) as e:
        print(f'HATA metin okunamadı: {e}', file=sys.stderr)
        return 2
    izler, kelime = tara(metin)
    for no, tur, soz in izler:
        print(f'satır {no}: [{tur}] {soz}')
    oran = 100 * len(izler) / max(kelime, 1)
    print(f'{len(izler)} iz, {kelime} kelime, 100 kelimede {oran:.1f}')
    return 1 if esik is not None and oran > esik else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
