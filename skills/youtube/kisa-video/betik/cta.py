#!/usr/bin/env python3
"""Kısa video (TikTok, Reels, Shorts) açıklamasındaki ve senaryosundaki isteği (CTA) denetler.

  python3 cta.py aciklama.txt
  python3 cta.py aciklama.txt --platform reels
  python3 cta.py aciklama.txt --platform shorts --baslik "Ekmek neden bayatlar?" --senaryo senaryo.txt

Çıkış: 0 bulgu yok · 1 bulgu var · 2 girdi okunamadı, boş ya da 20.000 karakterden uzun.

COK_ISTEK     birden çok istek türü (kaydet, gönder, yorum, takip, beğen, bağlantı, devamı, mesaj)
YEM           karşılığı içerik olmayan etkileşim isteği: beğen, arkadaşını etiketle, "EVET yaz", "katılıyorsan
              yoruma yaz", "🔥 bırak", "5 kişiyle paylaş", takas (f4f, like for like), ödül karşılığı beğeni/takip/yorum
YORUM_KAPISI  "yoruma X yaz, göndereyim": içeriğe tek yol yorumsa kapıdır (references/cta-ve-yem.md §3)
ILK_SATIR     istek açıklamanın ilk satırında ya da senaryonun ilk zaman kodunda
KAPANIS       "izlediğiniz için teşekkürler" türü kapanış
GENEL_ETIKET  #fyp, #viral, #keşfet gibi hiçbir konuyu söylemeyen etiket
SINIR         --platform verilirse resmî kaynaktan doğrulanmış sınır (references/platform-farklari.md):
              tiktok açıklama 2.200 UTF-16 birimi · reels 5 etiket · shorts başlık 100, açıklama 5.000,
              60'tan çok etiket (hepsi yok sayılır), açıklamada bağlantı (tıklanmaz)
ISTEK_UYUMSUZ açıklamadaki istek senaryodakinden farklı türde

Görünür kesim (ilk kaç karakter görünür) için kural yok: üç platformda da resmî sayı doğrulanamadı.
Senaryo satırı zaman koduyla başlar: `0:12 metin` ya da `[00:12] metin`.
Gerekçeli kabul: açıklamada bulgunun hemen üstündeki satıra `# cta-kabul: <neden>` (o satır uzunluğa ve isteğe
sayılmaz). Senaryo bulgusu kabul edilmez: senaryo düzeltilir.
Kalıp eşlemesidir: temiz çıkması isteğin iyi olduğunu göstermez, yalnız bilinen hataları eler.
"""
import argparse, collections, re, sys

Bulgu = collections.namedtuple("Bulgu", "kod yer metin mesaj")

KABUL = re.compile(r"^\s*#\s*cta-kabul:\s*\w")
KABUL_SATIRI = re.compile(r"^\s*#\s*cta-kabul:")
ETIKET = re.compile(r"(?:^|\s)(#\w+)")
BAGLANTI = re.compile(r"https?://\S+|\bwww\.\S+")
ZAMAN = re.compile(r"^\s*\[?(\d{1,2}:\d{2}(?::\d{2})?)\]?\s*[-–—:]?\s*(.*)$")

ALINTI = r"(?!\s+(?:diy|ded|dem[ei]|derdi))"  # "para gönder diyen adam": aktarılan söz istek değildir
EK = r"(?:[ıi]n(?:[ıi]z)?)"                    # -in, -ın, -iniz, -ınız
# "like at least" Türkçe "like at" değildir: yalnız cümle sonunda ya da noktalamadan önce sayılır
BEGEN_TR = (r"(?<!\bister )\bbe[gğ]en(?:in|iniz|meyi\b[^.!?\n]{0,40}\bunutma\w*|i b[ıi]rak\w*|iye bas\w*)?(?!\w)" + ALINTI
            + r"|\bkalp b[ıi]rak\w*|\blike at(?:" + EK + r"|may[ıi] unutma\w*)?(?=\s*(?:[.!,;:?]|$))")
BEGEN_EN = (r"\blike (?:if|for part|and (?:subscribe|follow|share))\b|\b(?:smash|hit|tap) (?:that |the )?like\b"
            r"|\bdouble[- ]tap\b|\b(?:drop|leave) a (?:like|heart)\b")
BEGEN = BEGEN_TR + "|" + BEGEN_EN
# ig-caption/caption.py aynı sözlüğü taşır (TR_ASKS); eşitliği test_cta.py sınar
TR_ISTEK = {
    "kaydet": r"\bkayde(?:t(?:meyi unutma\w*)?|din(?:iz)?)(?!\w)" + ALINTI,
    "gönder": r"\b(?:g[oö]nder|payla[sş]|yolla)(?:" + EK + r"|meyi unutma\w*|may[ıi] unutma\w*)?(?!\w)" + ALINTI,
    "yorum": r"\byorum\w*\b[^.!?\n]*\b(?:yaz|b[ıi]rak|yap)" + EK + r"?(?!\w)",
    "takip": r"\btakip (?:et(?:meyi unutma\w*)?|edin(?:iz)?)(?!\w)" + ALINTI + r"|\btakipte kal" + EK + r"?(?!\w)"
             r"|\babone ol(?:un|unuz|may[ıi] unutma\w*)?(?!\w)",
    "beğen": BEGEN_TR,
    "bağlantı": r"\bbio'?(?:da|daki|ya|mda|mdaki)(?!\w)|\bprofil\w*\s+(?:link|ba[gğ]lant[ıi])\w*|\blink\w* t[ıi]kla\w*",
    "devamı": r"\b(?:devam[ıi]|tamam[ıi])\b[^.!?\n]*\b(?:kanalda|profilde|izle\w*)",
    "mesaj": r"\b(?:dm|mesaj) (?:at|g[oö]nder|yaz)(?:in|ın)?(?!\w)",
}
EMIR = r"(?:^\s*|[.!?,;:]\s+|\b(?:and|so|then|please|now|just)\s+)"  # "nobody could tell me" istek değildir
EN_ISTEK = {
    "kaydet": r"\bsave (?:this|it)\b",
    "gönder": r"(?<!'ll )(?<!will )\b(?:send|share) (?:this|it|with)\b",  # "I'll send it" söz vermedir
    "yorum": r"\bcomment (?:below|down|your|what|which|with|if|['\"“]?\w+['\"”]? (?:and|for|to|below))\b"
             r"|\b(?:leave|drop) a comment\b|" + EMIR + r"(?:tell me|let me know)\b",
    "takip": r"\bfollow (?:me|us|for)\b|\bsubscribe\b",
    "beğen": BEGEN_EN,
    "bağlantı": r"\blink in (?:my |the )?bio\b|\bbio link\w*",
    "devamı": r"\bwatch the (?:full|whole)\b",
    "mesaj": r"\b(?:dm|message) me\b",
}
ISTEK = [(ad, re.compile(TR_ISTEK[ad] + "|" + EN_ISTEK[ad])) for ad in TR_ISTEK]
EMOJI = "[\U0001F300-\U0001FAFF\u2600-\u27BF]\ufe0f?"
ODUL = r"(?:çekili[sş]|hediye|ödül(?!lü)|\bgiveaway|\bprize|\bto win\b|\bto enter\b)"
EYLEM = r"(?:be[gğ]en|takip et|takip ed|abone ol|payla[sş]|etiketle|yorum yap|yorum yaz|\blike|\bfollow|\bshare|\bcomment|\btag)"
ODULLU = (r"(?:be[gğ]en|takip ed|abone ol|payla[sş]|etiketley|yorum yap|yorum yaz)(?:en|an)\w*[^.!?\n]*" + ODUL  # beğenenlere hediye
          + "|" + ODUL + r"\w*[^.!?\n]*" + EYLEM + r"(?!\w)"                                                 # çekiliş için takip et
          + r"|\b(?:like|follow|share|comment|tag)\b[^.!?\n]*" + ODUL)                                        # follow to win
YEM = [(ad, re.compile(d)) for ad, d in [
    ("beğeni isteği", BEGEN),
    ("etiketleme isteği", r"\b(?:arkada[sş]\w*|birini|ki[sş]iyi)\s+(?:\w+\s+){0,3}etiketle"
                          r"|\btag (?:a |your |\d+ |two |three |someone|somebody)"),
    ("sayılı paylaşım", r"\b(?:\d+|iki|üç|dört|be[sş]|on)\s+(?:ki[sş]i\w*|arkada[sş]\w*)\s+(?:\w+\s+){0,2}(?:payla[sş]|g[oö]nder)"
                        r"|\b(?:share|send)\b[^.!?\n]*\b(?:\d+|three|five|ten) (?:friends|people)\b"),
    ("evet/hayır yorumu", r"\b(?:evet|hay[ıi]r|amin|kat[ıi]l[ıi]yorum)\b['\"”’]?\s+(?:yaz|b[ıi]rak)"
                          r"|\bkat[ıi]l[ıi]yorsan\w*\b[^.!?\n]{0,60}\byorum\w*\b[^.!?\n]{0,40}\b(?:yaz|b[ıi]rak)"
                          r"|\b(?:comment|type|write|say)\s+['\"“]?(?:yes|no|amen)\b"),
    ("emoji yorumu", "(?:" + EMOJI + r")+\s*(?:emojisi\w*\s+)?(?:b[ıi]rak|koy|yaz)" + EK + r"?(?!\w)"
                     r"|\b(?:drop|leave|comment) (?:a |an |the )?" + EMOJI),
    ("etkileşim takası", r"\b(?:l4l|f4f|s4s|sub4sub|like for like|follow for follow|takibe takip|takip edeni takip)\b"),
    ("ödül karşılığı etkileşim", ODULLU),
]]
# "yorumlara yazdığınız sorular" çağrı değildir: yaz, yazın, yazana, yazarsan
KAPI_CAGRI = re.compile(r"\byorum\w*\b[^\n]*\byaz(?:[ıi]n(?:[ıi]z)?|an\w*|arsan\w*)?(?!\w)|\bcomment\b")
KAPI_TESLIM = re.compile(r"\b(?:g[oö]nder(?:eyim|ece[gğ]im|iyorum|irim|elim|iriz)|at(?:ay[ıi]m|ar[ıi]m|aca[gğ][ıi]m|[ıi]yorum|al[ıi]m|ar[ıi]z)"
                         r"|ilet(?:eyim|irim|ece[gğ]im)|yolla(?:yay[ıi]m|r[ıi]m)|dm\w*)(?!\w)"
                         r"|\bi(?:'ll| will) (?:send|dm|message)\b|\b(?:send|dm|message) you\b")
KAPANIS = re.compile(r"izledi[gğ]in\w* için te[sş]ekk[uü]r\w*|\bthank(?:s| you) for watching\b"
                     r"|sonraki videoda g[oö]r[uü][sş]\w*|\bho[sş]ça ?kal\w*|\bkendinize iyi bak\w*"
                     r"|\bthat'?s (?:it|all) for (?:today|now|this video)\b")
GENEL = {"#fyp", "#fypシ", "#foryou", "#foryoupage", "#viral", "#viralvideo", "#viralreels", "#tiktokviral", "#trending",
         "#explore", "#explorepage", "#keşfet", "#kesfet", "#keşfetteyiz", "#kesfetteyiz", "#öneçıkar", "#onecikar",
         "#beniöneçıkar", "#takipet", "#like4like", "#instagood", "#reelsinstagram", "#xyzbca"}
# shortcut: kalıplar tek satırda ikinci dereceden yavaşlar (60 KB ~10 sn), en uzun gerçek açıklama 5.000 karakter;
# daha uzun metin denetlenecekse "[^.!?\n]*" aralıkları sınırlanıp kalıplar doğrusal yazılır
UZUN = 20000
KAPI_MESAJ = {
    None: "içerik yorum yazmadan da açıkta mı (profil bağlantısı, sabit yorum)? Tek yol yorumsa Meta'nın kapı kuralına girer",
    "reels": "içerik yorum yazmadan da açıkta mı (profil bağlantısı, sabit yorum)? Tek yol yorumsa Meta'nın kapı kuralına girer; "
             "mesaj yalnız resmî özel yanıtla, yorumu yazana tek mesaj",
    "tiktok": "TikTok'ta yoruma otomatik mesaj için resmî araç doğrulanmadı ve otomasyon yasak; bağlantıyı profile koy, yorumu elle yanıtla",
    "shorts": "YouTube'da izleyiciye özel mesaj yok, Shorts yorumundaki ve açıklamasındaki bağlantı tıklanmaz; ilgili videoyu ya da kanal bağlantısını göster",
}


def tr_kucuk(s):
    """İ→i, I→ı; str.lower() İ'yi iki karaktere çevirir ve I'yı i yapar."""
    return s.replace("İ", "i").replace("I", "ı").lower()


def kucukler(s):
    """Türkçe ve İngilizce küçültme: "LINK IN BIO" Türkçe kuralla "lınk ın bıo" olur, İngilizce kalıp onu bulamaz."""
    return {tr_kucuk(s), s.replace("İ", "i").lower()}


def _var(desen, bicimler):
    return any(desen.search(b) for b in bicimler)


def _satirlar(metin):
    """[(no, ham, küçük harfli ve etiketsiz biçimler)]: kabul satırları ve boş satırlar dışarıda."""
    cikti = []
    for no, ham in enumerate(metin.split("\n"), 1):
        if ham.strip() and not KABUL_SATIRI.match(ham):
            cikti.append((no, ham.strip(), kucukler(ETIKET.sub(" ", ham))))
    return cikti


def _istek_turleri(satirlar):
    """{tür: ilk görüldüğü satır no}, görülme sırasıyla."""
    bulunan = {}
    for no, _, kucuk in satirlar:
        for ad, desen in ISTEK:
            if ad not in bulunan and _var(desen, kucuk):
                bulunan[ad] = no
    return bulunan


def istekler(metin):
    return list(_istek_turleri(_satirlar(metin)))


def _tara(metin, ad, yer):
    """Bir metnin (açıklama ya da senaryo) kendi içindeki bulguları. yer(no) -> 'dosya:satır' ya da zaman kodu."""
    satirlar, bulgular = _satirlar(metin), []
    for no, ham, kucuk in satirlar:
        yemler = [tur for tur, desen in YEM if _var(desen, kucuk)]
        if yemler:
            bulgular.append(Bulgu("YEM", yer(no), ham, ", ".join(yemler) + ": karşılığı içerik olan tek istekle değiştir ya da sil"))
        if _var(KAPI_CAGRI, kucuk) and _var(KAPI_TESLIM, kucuk):
            bulgular.append(Bulgu("YORUM_KAPISI", yer(no), ham, None))
        if _var(KAPANIS, kucuk):
            bulgular.append(Bulgu("KAPANIS", yer(no), ham, "son saniye/satır isteğe ya da başa dönen cümleye ayrılır"))
    turler = _istek_turleri(satirlar)
    if len(turler) > 1:
        ikinci = list(turler.values())[1]
        bulgular.append(Bulgu("COK_ISTEK", yer(ikinci), ", ".join(turler), "%d istek türü; içerik türüne uyan biri kalır" % len(turler)))
    if satirlar and any(_var(d, satirlar[0][2]) for _, d in ISTEK):
        bulgular.append(Bulgu("ILK_SATIR", yer(satirlar[0][0]), satirlar[0][1],
                              "%s isteğe değil kancaya ve aranan söze ayrılır; istek sona" % ad))
    return bulgular, turler


def _senaryo_coz(senaryo):
    """Zaman kodlu satırları 'metin' satırlarına çevirir; {satır no: zaman kodu}."""
    metinler, kodlar = [], {}
    for no, ham in enumerate(senaryo.split("\n"), 1):
        e = ZAMAN.match(ham)
        if e:
            kodlar[no] = e.group(1)
        metinler.append(e.group(2) if e else ham)
    return "\n".join(metinler), kodlar


def denetle(metin, platform=None, senaryo=None, baslik=None, ad="açıklama"):
    """(kalan bulgular, gerekçeyle kabul edilenler). UZUN'dan uzun metinde ValueError."""
    for ne, m in (("açıklama", metin), ("senaryo", senaryo or "")):
        if len(m) > UZUN:
            raise ValueError("%s çok uzun: %d karakter (üst sınır %d)" % (ne, len(m), UZUN))
    ham_satirlar = metin.split("\n")
    bulgular, turler = _tara(metin, "ilk satır", lambda no: "%s:%d" % (ad, no))
    for b in bulgular:
        if b.kod == "YORUM_KAPISI":
            bulgular[bulgular.index(b)] = b._replace(mesaj=KAPI_MESAJ[platform])

    etiketler = [(no, e) for no, ham in enumerate(ham_satirlar, 1) if not KABUL_SATIRI.match(ham) for e in ETIKET.findall(ham)]
    genel = [(no, e) for no, e in etiketler if kucukler(e) & GENEL]
    if genel:
        bulgular.append(Bulgu("GENEL_ETIKET", "%s:%d" % (ad, genel[0][0]), " ".join(e for _, e in genel),
                              "konuyu söylemiyor; yerine konu etiketi ya da hiç"))

    govde = "\n".join(s for s in ham_satirlar if not KABUL_SATIRI.match(s)).strip()

    def sinir(no, parca, mesaj):
        bulgular.append(Bulgu("SINIR", "%s:%d" % (ad, no), parca, mesaj))

    if platform == "tiktok":
        birim = len(govde.encode("utf-16-le")) // 2
        if birim > 2200:
            sinir(1, "%d birim" % birim, "TikTok video açıklaması en çok 2.200 UTF-16 birimi (emoji 2 sayılır)")
    elif platform == "reels":
        if len(etiketler) > 5:
            sinir(etiketler[5][0], "%d etiket" % len(etiketler), "Instagram gönderi başına en çok 5 etiket alıyor")
    elif platform == "shorts":
        if len(govde) > 5000:
            sinir(1, "%d karakter" % len(govde), "YouTube açıklaması en çok 5.000 karakter")
        if len(etiketler) > 60:
            sinir(etiketler[60][0], "%d etiket" % len(etiketler), "60'tan çok etikette YouTube hepsini yok sayar")
        for no, ham in enumerate(ham_satirlar, 1):
            if BAGLANTI.search(ham) and not KABUL_SATIRI.match(ham):
                sinir(no, ham.strip(), "Shorts açıklamasındaki bağlantı tıklanmaz; ilgili video bağlantısını ya da kanal profil bağlantısını kullan")
                break
        if baslik is not None and len(baslik) > 100:
            bulgular.append(Bulgu("SINIR", "başlık", "%d karakter" % len(baslik), "YouTube başlığı en çok 100 karakter"))

    if senaryo:
        duz, zaman = _senaryo_coz(senaryo)
        s_bulgu, s_tur = _tara(duz, "ilk saniyeler", lambda no: "senaryo %s" % zaman.get(no, "satır %d" % no))
        bulgular += [b._replace(mesaj=KAPI_MESAJ[platform]) if b.kod == "YORUM_KAPISI" else b for b in s_bulgu]
        if turler and s_tur and not set(turler) & set(s_tur):
            bulgular.append(Bulgu("ISTEK_UYUMSUZ", "senaryo", "açıklama: %s · senaryo: %s" % (", ".join(turler), ", ".join(s_tur)),
                                  "videoda söylenen istek ile açıklamadaki aynı olur"))

    kalan, kabul = [], []
    for b in bulgular:
        e = re.match(re.escape(ad) + r":(\d+)$", b.yer)
        ust = ham_satirlar[int(e.group(1)) - 2] if e and int(e.group(1)) >= 2 else ""
        (kabul if KABUL.match(ust) else kalan).append(b)
    return kalan, kabul


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("girdi", help="açıklama metni dosyası (- = stdin)")
    p.add_argument("--platform", choices=["tiktok", "reels", "shorts"])
    p.add_argument("--senaryo", help="zaman kodlu senaryo dosyası")
    p.add_argument("--baslik", help="Shorts başlığı (yalnız --platform shorts)")
    a = p.parse_args()
    try:
        metin = sys.stdin.read() if a.girdi == "-" else open(a.girdi, encoding="utf-8-sig").read()  # -sig: BOM ilk satıra yapışmasın
        senaryo = open(a.senaryo, encoding="utf-8-sig").read() if a.senaryo else None
    except (OSError, UnicodeDecodeError) as h:
        print("okunamadı: %s" % h, file=sys.stderr)
        return 2
    if not metin.strip():
        print("boş metin: %s" % a.girdi, file=sys.stderr)
        return 2
    ad = "stdin" if a.girdi == "-" else a.girdi
    try:
        kalan, kabul = denetle(metin, a.platform, senaryo, a.baslik, ad)
    except ValueError as h:
        print(str(h), file=sys.stderr)
        return 2
    for b in kalan:
        print("%-13s %s  %s\n%14s%s" % (b.kod, b.yer, b.metin[:90], "", b.mesaj))
    for b in kabul:
        print("KABUL         %s  %s (%s)" % (b.yer, b.kod, b.metin[:60]))
    tur = istekler(metin)
    print("platform %s · istek: %s · %d bulgu · %d gerekçeyle kabul edildi" % (
        a.platform or "belirtilmedi (sınır denetlenmedi)", ", ".join(tur) or "yok (bu video ne için?)", len(kalan), len(kabul)))
    return 1 if kalan else 0


if __name__ == "__main__":
    sys.exit(main())
