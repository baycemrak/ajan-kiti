#!/usr/bin/env python3
"""Skill açıklamaları arasındaki sözcük çakışmasını ölçer (API'sız, belirleyici).

  python3 araclar/tetik.py rapor      # sorgu başına sıra, karışan çiftler, eşsiz tetiği olmayanlar
  python3 araclar/tetik.py kontrol    # özet; ilk-üç oranı TABAN_ILK3'ün ya da hiçbiri oranı TABAN_HICBIRI'nin
                                      # altındaysa çıkış 1; TSV'de skill ya da `-` sorgusu yoksa çıkış 2
  python3 araclar/tetik.py rapor --model --model-adi <model>   # isteğe bağlı: modelin seçimiyle karşılaştır
  python3 araclar/tetik.py istem > istem.txt     # anahtarsız model ölçümü: bu metni bir modele/alt ajana ver
  python3 araclar/tetik.py puanla --secim s.tsv  # modelin `numara<TAB>skill` yanıtını beklenenle karşılaştır
                                                 # çıkış 1: yanıtsız sorgu var · 2: dosya ya da biçim okunamadı

Sorgular: testler/tetik.tsv — `sorgu<TAB>beklenen-skill` (`-` = hiçbiri), isteğe bağlı üçüncü sütun `komsu`.

Bu puan bir modelin hangi skill'i seçeceğini KANITLAMAZ; model anlamı okur, bu betik yalnız sözcük sayar.
İşe yaradığı yer: iki açıklamanın aynı sözcüklerle yarıştığını, bir skill'in kendi sorgusunda bile öne
çıkamadığını ve tetik sözlerinin hiçbiri kendine özgü olmayan skill'i göstermek.

Puan: sorgudaki her kök için idf(kök) × ağırlık(skill, kök) toplanır.
  kök      Türkçe küçük harf (I→ı, İ→i), sonra noktasız/şapkalı harf katlanır, ilk 5 harf (kaba ek kırpma);
           kesme işaretinden sonraki ek atılır (CLAUDE.md'ye → claud, md)
  ağırlık  açıklamada düz geçiyorsa 1; tırnak içindeki tetik sözünde ya da skill adında geçiyorsa 1 + 2/k
           (k = o sözün farklı kök sayısı): tek sözcüklü söz 3, iki köklü 2, üç köklü 1,67 — yazar sözü
           tırnağa aldı, içindeki sözcükleri tek tek değil
  idf      ln(1 + skill sayısı / kökün geçtiği skill sayısı) — herkeste geçen sözcük az sayılır
  ek       skill'in en az iki köklü bir tetik sözünün bütün kökleri sorgudaysa o köklerin idf'i bir kez daha

Tetiklenme (`-` sorguları): puan ESIK_HICBIRI'yi geçer VE sorguyla en az TABAN_KOK farklı kök ortaktır ya da
ortak kök tek başına tetiktir (tek sözcüklü tetik sözü / tek köklü ad). Az geçen bir kökün idf'i yüksektir
ama 79 açıklamada az geçmek o sözcüğü ayırt edici yapmaz ("sil", "liste"); tek ortak sözcük kanıt sayılmaz.

--model kipi ANTHROPIC_API_KEY ortamda varsa her sorgu için bir Messages API çağrısı yapar (ücretli:
sorgu başına bütün açıklama listesi, ~10 bin giriş token'ı; sistem istemi önbelleğe işaretlenir).
Anahtar yoksa "atlandı" der. İstek biçimi: https://platform.claude.com/docs/en/api/messages/create
"""
import argparse
import collections
import glob
import json
import math
import os
import pathlib
import re
import sys
import urllib.request

KIT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(KIT, "araclar"))
import aciklama as _aciklama  # noqa: E402  (frontmatter ayrıştırıcısı tek yerde)

# Ölçüm 26.12.2026 (80 skill, 297 skill sorgusu): ilk-1 %94,3 · ilk-3 %97,6 · hiçbiri 53/62.
# Aynı gün, söz ağırlığı bölünmeden ve kök tabanı yokken: 222 sorguda ilk-1 %91,4 · ilk-3 %95,9 · hiçbiri 8/12.
# Tabanlar bugünkü değerin biraz altında (bir skill sorgusu ≈ %0,36; bir `-` sorgusu ≈ %1,6); açıklama düzeldikçe
# yeniden ölç ve yükselt.
TABAN_ILK3 = 0.95
# `-` sorgularında hiçbir skill'in tetiklenmediği oran (yanlış tetik koruması); bugün 53/62 = %85,5.
TABAN_HICBIRI = 0.80
# En iyi puan bunun altındaysa "hiçbir skill tetiklenmez" sayılır (yalnız `-` sorgularında kullanılır).
ESIK_HICBIRI = 6.0
KOK_UZUNLUGU = 5
AGIRLIK_TETIK = 3
# Tek başına tetik olmayan tek ortak kök skill'i tetiklemez (bkz. üstte "Tetiklenme").
TABAN_KOK = 2
API_SURUMU = "2026-10-21"
API_ADRESI = "https://api.anthropic.com/v1/messages"

DURAK = set("""
ve veya ya da de ki ile için gibi bir bu şu o ne mi mı mu mü mıdır midir nasıl neden hangi kadar daha en çok
her hiç değil var yok olan olarak olsun ise ama fakat ancak yalnız sadece göre üzere önce sonra kendi öbür
bana beni bize bizi sen ben biz siz onu ona bunu buna şunu bunun onun dendiğinde denince kullan kullanma
kullanır yap yapar yapalım et eder lütfen
the a an and or of to in on for with from by is are was be it its this that these those as at any not no
do does use used using when what which who how why my me we you your our i can could should want wants
please make also than then into out up about
""".split())

HARF = str.maketrans("ıâîû", "iaiu")
SOZCUK = re.compile(r"[a-zçğıöşüâîû0-9]+")
KESME_EKI = re.compile(r"(?<=\w)['’]\w+")
TIRNAK = re.compile(r"\"([^\"]{2,80})\"|“([^”]{2,80})”|「([^」]{2,80})」|(?<![\w'])'([^']{3,80})'(?!\w)")


def kucult(metin):
    """Türkçe küçük harf: str.lower() I'yı i, İ'yi i̇ yapar."""
    return metin.replace("I", "ı").replace("İ", "i").lower()


def kok(sozcuk):
    """Kaba kök: ı/i ve şapkalı harf katlanır (Instagram = instagram), ilk 5 harf alınır."""
    return sozcuk.translate(HARF)[:KOK_UZUNLUGU]


def kokler(metin):
    """Metindeki anlamlı sözcüklerin kökleri, sırayla; durak sözcükler ve tek harfliler atılır."""
    metin = KESME_EKI.sub("", kucult(metin))
    return [kok(s) for s in SOZCUK.findall(metin) if len(s) > 1 and s not in DURAK]


def tetik_sozleri(aciklama):
    return [next(g for g in m.groups() if g) for m in TIRNAK.finditer(aciklama)]


class Dizin:
    """Skill adı → açıklama sözlüğünden kök ağırlıklarını ve idf'i kurar."""

    def __init__(self, aciklamalar):
        self.adlar = sorted(aciklamalar)
        self.agirlik, self.sozler = {}, {}
        for ad in self.adlar:
            a = dict.fromkeys(kokler(aciklamalar[ad]), 1)
            sozler = [kokler(s) for s in tetik_sozleri(aciklamalar[ad])]
            for soz in [kokler(ad)] + sozler:
                for k in soz:  # sözün ağırlığı köklerine bölünür; kök birkaç sözdeyse en ağırı
                    a[k] = max(a.get(k, 0), 1 + (AGIRLIK_TETIK - 1) / len(set(soz)))
            self.agirlik[ad] = a
            self.sozler[ad] = [s for s in sozler if s]
        gecis = collections.Counter(k for a in self.agirlik.values() for k in a)
        self.gecis = gecis
        self.idf = {k: math.log(1 + len(self.adlar) / n) for k, n in gecis.items()}

    def puan(self, sorgu_kokleri, ad):
        a = self.agirlik[ad]
        p = sum(self.idf[k] * a[k] for k in sorgu_kokleri if k in a)
        for soz in self.sozler[ad]:
            if len(soz) > 1 and sorgu_kokleri.issuperset(soz):
                p += sum(self.idf[k] for k in set(soz))
        return p

    def sirala(self, sorgu):
        """[(skill, puan)] — puana göre azalan, eşitlikte ada göre; aynı girdi hep aynı sırayı verir."""
        q = set(kokler(sorgu))
        return sorted(((ad, round(self.puan(q, ad), 3)) for ad in self.adlar), key=lambda x: (-x[1], x[0]))

    def tetiklenen(self, sorgu):
        """Sorgunun tetiklediği ilk (skill, puan); hiçbiri tetiklenmiyorsa None."""
        q = set(kokler(sorgu))
        for ad, p in self.sirala(sorgu):
            if p < ESIK_HICBIRI:
                return None
            ortak = [self.agirlik[ad][k] for k in q if k in self.agirlik[ad]]
            if len(ortak) >= TABAN_KOK or max(ortak) >= AGIRLIK_TETIK:
                return ad, p
        return None

    def essiz_tetik(self, ad):
        """Skill'in tetik sözlerinde (tırnak içi + ad) geçen ve başka hiçbir skill'de geçmeyen kökler."""
        return {k for k, w in self.agirlik[ad].items() if w > 1 and self.gecis[k] == 1}

    def benzerlik(self, a, b):
        """İki açıklamanın idf ağırlıklı kosinüs benzerliği (0–1)."""
        va = {k: w * self.idf[k] for k, w in self.agirlik[a].items()}
        vb = {k: w * self.idf[k] for k, w in self.agirlik[b].items()}
        boy = math.sqrt(sum(x * x for x in va.values()) * sum(x * x for x in vb.values()))
        return sum(va[k] * vb[k] for k in va.keys() & vb.keys()) / boy if boy else 0.0

    def ortak(self, a, b, n=6):
        ortak = self.agirlik[a].keys() & self.agirlik[b].keys()
        return sorted(ortak, key=lambda k: -self.idf[k] * self.agirlik[a][k] * self.agirlik[b][k])[:n]


def aciklamalari_oku():
    sonuc = {}
    for yol in sorted(glob.glob(os.path.join(KIT, "skills", "*", "*", "SKILL.md"))):
        sonuc[os.path.basename(os.path.dirname(yol))] = _aciklama.aciklama(_aciklama.oku(yol)[0])
    return sonuc


def tsv_coz(metin, adlar):
    """[(sorgu, beklenen, etiket)]; bilinmeyen skill adı ValueError."""
    satirlar = []
    for no, satir in enumerate(metin.splitlines(), 1):
        if not satir.strip() or satir.startswith("#"):
            continue
        parca = [p.strip() for p in satir.split("\t")]
        if len(parca) < 2 or not parca[0]:
            raise ValueError(f"satır {no}: 'sorgu<TAB>skill' bekleniyor")
        if parca[1] != "-" and parca[1] not in adlar:
            raise ValueError(f"satır {no}: bilinmeyen skill '{parca[1]}'")
        satirlar.append((parca[0], parca[1], parca[2] if len(parca) > 2 else ""))
    return satirlar


def degerlendir(dizin, satirlar):
    s = {"skill_sorgu": 0, "ilk1": 0, "ilk3": 0, "hicbiri": 0, "hicbiri_dogru": 0,
         "karisan": collections.Counter(), "kacan": [], "yanlis_tetik": [], "one_cikan": set()}
    for sorgu, beklenen, _ in satirlar:
        sira = dizin.sirala(sorgu)
        if beklenen == "-":
            s["hicbiri"] += 1
            tetiklenen = dizin.tetiklenen(sorgu)
            if tetiklenen is None:
                s["hicbiri_dogru"] += 1
            else:
                s["yanlis_tetik"].append((sorgu, tetiklenen))
            continue
        s["skill_sorgu"] += 1
        yer = [ad for ad, _ in sira].index(beklenen)
        if sira[yer][1] == 0:
            yer = len(sira)  # hiç eşleşme yok: alfabetik sıra şans eseri öne almasın
        s["ilk1"] += yer == 0
        s["ilk3"] += yer < 3
        if yer == 0:
            s["one_cikan"].add(beklenen)
        else:
            s["karisan"][(beklenen, sira[0][0])] += 1
            s["kacan"].append((sorgu, beklenen, yer + 1 if yer < len(sira) else None, sira[:3]))
    return s


def model_istegi(aciklamalar, sorgu, model_adi):
    liste = "\n".join(f"- {ad}: {aciklamalar[ad]}" for ad in sorted(aciklamalar))
    sistem = ("Aşağıda bir kod ajanının skill listesi var (ad: açıklama). Kullanıcı mesajı için ajanın "
              "ÖNCE çağırması gereken tek skill'in adını yaz. Hiçbiri gerekmiyorsa yalnız - yaz. "
              "Başka hiçbir şey yazma.\n\n" + liste)
    return {"model": model_adi, "max_tokens": 256,
            "system": [{"type": "text", "text": sistem, "cache_control": {"type": "ephemeral"}}],
            "messages": [{"role": "user", "content": sorgu}]}


def model_yaniti(yanit, adlar):
    """Yanıttaki metin bloklarından skill adını çıkarır; tanınmayan yanıt '?'."""
    metin = "".join(b.get("text", "") for b in yanit.get("content", []) if b.get("type") == "text")
    metin = metin.strip().strip("`'\" .")
    if metin in adlar or metin == "-":
        return metin
    bulunan = [ad for ad in adlar if re.search(rf"(?<![\w-]){re.escape(ad)}(?![\w-])", metin)]
    return bulunan[0] if len(bulunan) == 1 else "?"


def model_kipi(aciklamalar, satirlar, model_adi, ortam=os.environ, api_surumu=API_SURUMU):
    """Anahtar yoksa None döner (atlandı). Ağ ya da API hatası yutulmaz, olduğu gibi yükselir."""
    anahtar = ortam.get("ANTHROPIC_API_KEY")
    if not anahtar:
        print("model kipi atlandı: ANTHROPIC_API_KEY ortamda yok.")
        return None
    adlar, dogru, yanlis = set(aciklamalar), 0, []
    for sorgu, beklenen, _ in satirlar:
        istek = urllib.request.Request(
            API_ADRESI, data=json.dumps(model_istegi(aciklamalar, sorgu, model_adi)).encode(),
            headers={"Content-Type": "application/json", "anthropic-version": api_surumu,
                     "Authorization": "Bearer " + anahtar})
        with urllib.request.urlopen(istek, timeout=120) as y:
            secilen = model_yaniti(json.load(y), adlar)
        if secilen == beklenen:
            dogru += 1
        else:
            yanlis.append((sorgu, beklenen, secilen))
    print(f"model ({model_adi}): {dogru}/{len(satirlar)} sorguda beklenen skill seçildi.")
    for sorgu, beklenen, secilen in yanlis:
        print(f"  {beklenen:24s} ← model: {secilen:24s} | {sorgu}")
    return dogru, yanlis


def istem_metni(aciklamalar, satirlar):
    """API anahtarı olmadan ölçüm: beklenen yanıtı içermeyen, numaralı sorgu listesi."""
    liste = "\n".join(f"- {ad}: {aciklamalar[ad]}" for ad in sorted(aciklamalar))
    sorgular = "\n".join(f"{i}\t{sorgu}" for i, (sorgu, _, _) in enumerate(satirlar, 1))
    return ("Aşağıda bir kod ajanının skill listesi var (ad: açıklama). Altındaki her numaralı kullanıcı mesajı "
            "için ajanın ÖNCE çağırması gereken tek skill'in adını seç; hiçbiri gerekmiyorsa - yaz. Her mesajı "
            "ötekilerden bağımsız değerlendir. Yanıt biçimi: her satırda `numara<TAB>skill-adı`, başka hiçbir şey.\n\n"
            "## Skill'ler\n" + liste + "\n\n## Mesajlar\n" + sorgular + "\n")


def puanla(satirlar, secim_metni, adlar):
    """`numara<TAB>skill` satırlarını beklenenle karşılaştırır. Döner: (doğru, toplam, yanlışlar, eksik numaralar).

    Satır esnek okunur: baştaki ilk sayı + ardından gelen ilk ad (ya da `-`), gerisi atılır. `12<TAB>ad<TAB>gerekçe`,
    `12: ad`, `12) ad`, `12. `ad``, `12 - ad`, markdown tablo satırı `| 12 | ad |` ve baştaki BOM kabul edilir.
    """
    secim = {}
    for satir in secim_metni.splitlines():
        m = re.match(r"[\s|*`\ufeff]*(\d+)\s*[.):]?\s*(.*)", satir)
        if not m:
            continue
        kalan = m.group(2)
        if "\t" in satir or "|" in satir:  # sütunlu: sayıdan sonraki ilk dolu hücre
            kalan = next((h for h in re.split(r"[\t|]", kalan) if h.strip()), "")
        else:  # `12 - ad`: tire ayraçtır; tek başına tire "hiçbiri"dir
            kalan = re.sub(r"^[-–—:]\s+(?=\S)", "", kalan)
        sozcuk = kalan.strip(" `*").split()
        if sozcuk:
            ad = "-" if sozcuk[0] in ("–", "—") else sozcuk[0].strip("`*,;")
            secim[int(m.group(1))] = ad if ad in adlar or ad == "-" else "?"
    dogru, yanlis, eksik = 0, [], []
    for i, (sorgu, beklenen, _) in enumerate(satirlar, 1):
        if i not in secim:
            eksik.append(i)
        elif secim[i] == beklenen:
            dogru += 1
        else:
            yanlis.append((sorgu, beklenen, secim[i]))
    return dogru, len(satirlar), yanlis, eksik


def yuzde(a, b):
    return f"{a}/{b} (%{100 * a / b:.1f})" if b else "0/0"


def ozet(s):
    print(f"skill sorgusu: ilk-1 {yuzde(s['ilk1'], s['skill_sorgu'])} · ilk-3 {yuzde(s['ilk3'], s['skill_sorgu'])}"
          f" · hiçbiri {yuzde(s['hicbiri_dogru'], s['hicbiri'])} (eşik {ESIK_HICBIRI}, en az {TABAN_KOK} ortak kök)")


def kontrol(s):
    """(çıkış kodu, hata satırları): 0 tabanlar tutuyor · 1 taban altı · 2 ölçülecek sorgu yok."""
    if not s["skill_sorgu"] or not s["hicbiri"]:
        return 2, [f"HATA: tabanlar ölçülemedi: TSV'de {s['skill_sorgu']} skill sorgusu, {s['hicbiri']} `-` (hiçbiri) "
                   "sorgusu var; ikisinden de en az bir satır gerekir."]
    hatalar = []
    oran = s["ilk3"] / s["skill_sorgu"]
    if oran < TABAN_ILK3:
        hatalar.append(f"HATA: ilk-üç oranı %{100 * oran:.1f}, taban %{100 * TABAN_ILK3:.0f}. "
                       "Yeni/değişen açıklama komşusuyla aynı sözcüklerle yarışıyor: `tetik.py rapor`a bak.")
    oran = s["hicbiri_dogru"] / s["hicbiri"]
    if oran < TABAN_HICBIRI:
        hatalar.append(f"HATA: hiçbiri oranı %{100 * oran:.1f}, taban %{100 * TABAN_HICBIRI:.0f}. Skill gerektirmeyen "
                       "sorgular skill tetikliyor: `tetik.py rapor`da \"Hiçbiri beklenirken tetiklenen\"e bak.")
    return (1 if hatalar else 0), hatalar


def rapor(dizin, s):
    ozet(s)
    print("\nBeklenen skill ilk sırada değil (sorgu → ilk üç):")
    for sorgu, beklenen, yer, ilk3 in s["kacan"]:
        print(f"  [{yer or '—'}] {beklenen:22s} | {sorgu}\n       → " + ", ".join(f"{a} {p:.1f}" for a, p in ilk3))
    print("\nHiçbiri beklenirken tetiklenen:")
    for sorgu, (ad, p) in s["yanlis_tetik"]:
        print(f"  {ad} {p:.1f} | {sorgu}")
    print("\nEn çok karışan çiftler (beklenen ← öne geçen · kaç sorguda · açıklama benzerliği · ortak kökler):")
    for (a, b), n in sorted(s["karisan"].items(), key=lambda x: (-x[1], -dizin.benzerlik(*x[0]), x[0]))[:20]:
        print(f"  {a:22s} ← {b:22s} {n}  {dizin.benzerlik(a, b):.2f}  {' '.join(dizin.ortak(a, b))}")
    print("\nSözcükleri en çok örtüşen açıklama çiftleri (sorgudan bağımsız):")
    ciftler = [(dizin.benzerlik(a, b), a, b) for i, a in enumerate(dizin.adlar) for b in dizin.adlar[i + 1:]]
    for b, x, y in sorted(ciftler, reverse=True)[:15]:
        print(f"  {b:.2f}  {x} · {y}: {' '.join(dizin.ortak(x, y))}")
    print("\nKendi sorgularının hiçbirinde ilk sıraya çıkamayan skill:")
    print("  " + (", ".join(sorted(set(dizin.adlar) - s["one_cikan"])) or "yok"))
    print("\nTetik sözü (tırnak içi + ad) hiç eşsiz olmayan skill:")
    print("  " + (", ".join(ad for ad in dizin.adlar if not dizin.essiz_tetik(ad)) or "yok"))
    print("\nTırnak içinde tetik sözü hiç olmayan skill:")
    print("  " + (", ".join(ad for ad in dizin.adlar if not dizin.sozler[ad]) or "yok"))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("kip", choices=["rapor", "kontrol", "istem", "puanla"])
    ap.add_argument("--secim", help="puanla için: modelin `numara<TAB>skill` yanıt dosyası; çıkış 0 hepsi yanıtlı, "
                                    "1 yanıtsız sorgu var, 2 dosya ya da biçim okunamadı")
    ap.add_argument("--tsv", default=os.path.join(KIT, "testler", "tetik.tsv"))
    ap.add_argument("--model", action="store_true", help="modelin seçimiyle de karşılaştır (ANTHROPIC_API_KEY ister)")
    ap.add_argument("--model-adi", help="--model için model kimliği; sabit yazılmaz")
    ap.add_argument("--api-surumu", default=API_SURUMU)
    a = ap.parse_args()
    if a.model and not a.model_adi:
        ap.error("--model için --model-adi gerekli")
    aciklamalar = aciklamalari_oku()
    satirlar = tsv_coz(pathlib.Path(a.tsv).read_text(encoding="utf-8"), set(aciklamalar))
    if a.kip == "istem":
        sys.stdout.write(istem_metni(aciklamalar, satirlar))
        return 0
    if a.kip == "puanla":
        if not a.secim:
            ap.error("puanla için --secim gerekli")
        try:
            secim_metni = pathlib.Path(a.secim).read_text(encoding="utf-8-sig")
        except (OSError, UnicodeDecodeError) as e:
            print(f"HATA: okunamadı: {e}", file=sys.stderr)
            return 2
        dogru, toplam, yanlis, eksik = puanla(satirlar, secim_metni, set(aciklamalar))
        if len(eksik) == toplam:  # 0/N sessizce "model hepsini bilemedi" gibi okunmasın
            print("HATA: biçim okunamadı: hiçbir satır `numara<TAB>skill-adı` olarak eşleşmedi "
                  f"(1–{toplam} arası numara bekleniyor).", file=sys.stderr)
            return 2
        print(f"model seçimi: {yuzde(dogru, toplam)} sorguda beklenen skill; {len(eksik)} sorgu yanıtsız.")
        for sorgu, beklenen, secilen in yanlis:
            print(f"  {beklenen:24s} ← model: {secilen:24s} | {sorgu}")
        return 1 if eksik else 0
    dizin = Dizin(aciklamalar)
    s = degerlendir(dizin, satirlar)
    if a.kip == "rapor":
        rapor(dizin, s)
    else:
        ozet(s)
    if a.model:
        model_kipi(aciklamalar, satirlar, a.model_adi, api_surumu=a.api_surumu)
    if a.kip == "kontrol":
        kod, hatalar = kontrol(s)
        for satir in hatalar:
            print(satir, file=sys.stderr if kod == 2 else sys.stdout)
        return kod
    return 0


if __name__ == "__main__":
    sys.exit(main())
