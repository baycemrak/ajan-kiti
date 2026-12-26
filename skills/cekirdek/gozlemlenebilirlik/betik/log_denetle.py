#!/usr/bin/env python3
"""Loglamanın iki ucunu denetler: logu yazan kaynak kod ve yazılmış log dosyası.

  python3 log_denetle.py kod <klasör|dosya>... [--hepsi]  # .py (ast ile) · .js .jsx .ts .tsx .mjs .cjs (kalıpla)
  python3 log_denetle.py log <dosya.jsonl|-> [--alanlar sure_ms,sonuc] [--tekrar 10] [--bozuk-esik 0.01]
                                              [--duzey-olcegi pino|python]

Çıkış: 0 bulgu yok (yalnız BILGI de 0) · 1 bulgu var · 2 dosya okunamadı, log boş ya da Python dosyası ayrıştırılamadı.

kod kipi
  YUT    yutulan hata: gövdesi yalnız pass/.../continue ya da sabit döndürme (`return None/False/[]`, JS
         `return null`) olan `except:` ve `except Exception:`, `suppress(Exception)`, boş `catch {}`,
         `.catch(() => {})`. Dar istisna (`except KeyError: pass`) bulgu değildir.
  BILGI  YUT'un hafif hâli, bulgu değil (çıkış kodunu etkilemez): try gövdesi TEK deyim ve o deyim bilinen bir
         ayrıştırma/temizlik çağrısı (JS `JSON.parse`, `new URL`, `parseInt`, `Number`, `unlinkSync`, `rmSync`,
         `process.kill`; Python `int`, `float`, `json.loads`, `os.remove`, `os.unlink`, `shutil.rmtree`), catch/except
         boş ya da sabit döndürüyor. Gövdede ikinci deyim, `await` ya da argümanda başka çağrı
         (`JSON.parse(readFileSync(p))`, `json.loads(r.text())`) varsa YUT kalır. `.catch(() => {})` hep YUT'tur.
  SIR    adı sır ya da kişisel veri çağrıştıran değer (password, token, secret, api_key, authorization, cookie,
         tckn, iban, email/eposta, telefon, kart_no…) ya da başlıkların tamamı (`req.headers`) print/console/logger
         çağrısına, `logger.bind(...)` / `logger.child(...)` bağlamına veriliyor. len(x), maskele(x), `x is None`,
         `!!x`, `x ? "var" : "yok"`, sabit değer, tek başlık (`headers["traceparent"]`) bulgu değildir. `id` yalnız
         son sözcükse zararsızdır (`token_id` zararsız, `id_token` hassas). Çıktıda yalnız AD yazar, değer yazmaz.
  DUZ    logger çağrısının iletisi f-string / + / % / .format / `${}` ile kuruluyor: değişken kısım alan olmalı.
         print ve console.* buna girmez (komut satırı çıktısı).
  PRINT  hata, except/catch içinde print ya da console.log/info ile bildiriliyor (düzey yok, stdout'a gider);
         blok yeniden fırlatıyor, çıkıyor ya da (Python) adı main, _main ya da cli olan fonksiyonda sıfır olmayan
         tam sayı döndürüyorsa (`return 2`, `return -1`: komut satırı aracının çıkış kodu) bulgu değildir. Başka
         fonksiyonda dönen sayı değerdir (`return 1`): bulgu çıkar.

log kipi (her satır bir JSON nesnesi)
  BICIM  ayrıştırılamayan satır oranı eşiğin üstünde    EKSIK  zaman / düzey / olay (ya da --alanlar) yok
  ZAMAN  zaman damgasında saat dilimi yok                DUZEY  tanınmayan düzey
  IZSIZ  iz/istek kimliği olmayan hata satırı            TEKRAR aynı hata --tekrar kez ya da daha çok
  SIR    hassas adlı alan dolu ya da metin içinde `parola=…`, `token: …`
  PII    değerde (metin ya da sayı) e-posta, TCKN, IBAN, taşıyıcı anahtar
  Sayısal düzey: --duzey-olcegi pino (varsayılan: 30 info, 40 warn, 50 error) ya da python (logging: 20 info,
  30 warn, 40 error, 50 fatal). Yanlış ölçek hataları uyarı sayar; logu yazan kütüphaneye göre seç.
  Boş log (0 satır) bulgu yok demek değildir: `HATA: log boş`, çıkış 2.
  Alan adları: zaman ts|time|timestamp|@timestamp|zaman · düzey level|levelname|severity|lvl|duzey ·
  olay event|msg|message|olay · iz trace_id|request_id|correlation_id|istek_id|iz_id (camelCase de).

Özet (kod kipi): bir kural 10'dan çok tekrarlıyorsa ilk 3 satırı basılır, kalanı tek satırda sayılır ("ve K yerde
daha (M dosya)" + olası kök neden): çoğu zaman tek kararın tekrarıdır (ör. yalnız metin alan logger → yüzlerce
DUZ). SIR ve OKUNAMADI hiç özetlenmez; BILGI satırları yalnız sayılır. `--hepsi` her satırı basar. Son satır kural
başına sayıyı ve kaç satırın özetlendiğini verir. Çıkış kodu özetten etkilenmez.

Muafiyet (kod kipi): bulgunun satırında ya da çağrının/bloğun satırlarından birinde yorum olarak
  log-denetle: yoksay <neden>
Test dosyaları, gizli klasörler, node_modules, venv, dist, build, vendor taranmaz (dosya adı açıkça verilirse taranır).

Kalıp eşlemesidir, kanıt değil: temiz çıkması sır sızmadığını göstermez (adı `veri` olan değişkende de parola
olabilir). JS tarafı sözdizimi ağacı kurmaz; regex sabitleri içindeki tırnak yanlış okunabilir.
JS'te istisna daraltılamaz: temizlikteki `.catch(() => {})` ve tek deyim olmayan her boş catch YUT çıkar (aynı
gövde başka hatayı da yutabilir); bilinçliyse `log-denetle: yoksay <neden>`.
DUZ, iletiyle birlikte alan almayan logger'da da (yalnız metin kabul eden sınıf) çıkar: o projede satırlar tek
kararın tekrarıdır, özet satırı bunu söyler; önce logger'ın alan desteğine bak.
Log kipi tekrar eden hata iletilerinin özetini basar: rakamlar, e-posta ve `ad=değer` değerleri gizlenir, satır
60 karakterde kesilir, ama ad-soyad gibi serbest metin kalıpla yakalanamaz. İleti özetleri kişisel veri
içerebilir; çıktıyı rapora ya da başka modele taşımadan önce temizle.
"""
import argparse, ast, collections, json, os, re, sys

Bulgu = collections.namedtuple("Bulgu", "yol satir kod mesaj")

YOKSAY = re.compile(r"log-denetle:\s*yoksay")
PY_UZANTI = (".py",)
JS_UZANTI = (".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs")
ATLA_KLASOR = {"node_modules", "venv", "dist", "build", "vendor", "__pycache__", "tests", "__tests__", "testler"}
TEST_DOSYA = re.compile(r"^test_|_test\.py$|\.(test|spec)\.[cm]?[jt]sx?$|\.min\.js$")

# --- hassas ad -------------------------------------------------------------------------------------
HASSAS = {"password", "passwd", "pwd", "parola", "sifre", "secret", "token", "apikey", "authorization", "cookie",
          "credential", "credentials", "tckn", "iban", "email", "eposta", "telefon", "phone", "cvv", "ssn", "headers"}
HASSAS_CIFT = {("api", "key"), ("access", "key"), ("private", "key"), ("secret", "key"), ("api", "anahtar"),
               ("gizli", "anahtar"), ("tc", "kimlik"), ("kimlik", "no"), ("kart", "no"), ("card", "number"),
               ("e", "posta"), ("e", "mail")}
ZARARSIZ = {"count", "sayi", "sayisi", "adet", "len", "length", "uzunluk", "id", "type", "tur", "turu", "tip",
            "valid", "gecerli", "exists", "var", "has", "is", "sent", "gonderildi", "hash", "ozet", "masked",
            "maskeli", "redacted", "expiry", "expires", "ttl", "field", "alan", "strength"}
GUVENLI_FONK = re.compile(r"(?i)^(len|bool|boolean|type|isinstance)$|mask|maske|redact|gizle|hash|sha\d|ozet")
_PARCA = re.compile(r"[A-Z]+(?![a-z])|[A-Z]?[a-z]+|\d+")


def hassas_ad(ad):
    """Ad, sözcüklerine bölünür; bir sözcük (ya da ardışık çift) hassas listede ve hiçbiri zararsız listede değilse True.
    `id` yalnız son sözcükken zararsız sayılır."""
    p = [s.lower() for s in _PARCA.findall(ad)]
    if not p or p[-1] == "id" or any(s in ZARARSIZ for s in p if s != "id"):  # id yalnız sonda zararsız: id_token hassas
        return False
    return any(s in HASSAS for s in p) or any(c in HASSAS_CIFT for c in zip(p, p[1:]))


# --- python ----------------------------------------------------------------------------------------
LOG_YONTEM = {"debug", "info", "warning", "warn", "error", "exception", "critical", "fatal", "log", "bind", "child"}
LOG_NESNE = {"log", "logs", "logger", "logging", "gunluk", "structlog", "loguru"}
GENIS = {"Exception", "BaseException"}
BILGI_MESAJ = "tek deyimlik ayrıştırma/temizlik denemesi (%s) hatada varsayılana düşüyor: bulgu sayılmaz"


def _son_ad(dugum):
    if isinstance(dugum, ast.Name):
        return dugum.id
    if isinstance(dugum, ast.Attribute):
        return dugum.attr
    if isinstance(dugum, ast.Call):
        return _son_ad(dugum.func)
    return ""


def _log_turu(cagri):
    """'print', 'logger' ya da None."""
    f = cagri.func
    if isinstance(f, ast.Name) and f.id == "print":
        return "print"
    if isinstance(f, ast.Attribute) and f.attr in LOG_YONTEM:
        if any(s.lower() in LOG_NESNE for s in _PARCA.findall(_son_ad(f.value))):
            return "logger"
    return None


def _guvenli(d):
    """Değeri sızdırmayan ifade: sabit, len()/maskele() gibi çağrı, karşılaştırma, not, dalları güvenli üçlü."""
    if isinstance(d, (ast.Constant, ast.Compare)):
        return True
    if isinstance(d, ast.UnaryOp) and isinstance(d.op, ast.Not):
        return True
    if isinstance(d, ast.Call):
        return bool(GUVENLI_FONK.search(_son_ad(d.func)))
    if isinstance(d, ast.IfExp):
        return _guvenli(d.body) and _guvenli(d.orelse)
    return False


def _basliklar(d):
    """`req.headers` gibi başlıkların tamamı: bütünü hassas, tek başlığı okumak (`[...]`, `.get(...)`, `.host`) değil."""
    return isinstance(d, (ast.Name, ast.Attribute)) and _son_ad(d).lower().endswith("headers")


def _hassaslar(d, bulunan):
    if _guvenli(d) and not isinstance(d, ast.IfExp):
        return
    if isinstance(d, ast.Name):
        if hassas_ad(d.id):
            bulunan.append(d.id)
    elif isinstance(d, ast.Attribute):
        if hassas_ad(d.attr):
            bulunan.append(d.attr)
        elif not _basliklar(d.value):
            _hassaslar(d.value, bulunan)
    elif isinstance(d, ast.Subscript):
        k = d.slice
        if isinstance(k, ast.Constant) and isinstance(k.value, str) and hassas_ad(k.value):
            bulunan.append(k.value)
        elif not _basliklar(d.value):
            _hassaslar(d.value, bulunan)
    elif isinstance(d, ast.Dict):
        for k, v in zip(d.keys, d.values):
            if isinstance(k, ast.Constant) and isinstance(k.value, str) and hassas_ad(k.value) and not _guvenli(v):
                bulunan.append(k.value)
            else:
                _hassaslar(v, bulunan)
    elif isinstance(d, ast.IfExp):
        _hassaslar(d.body, bulunan)
        _hassaslar(d.orelse, bulunan)
    elif isinstance(d, ast.Call):
        if isinstance(d.func, ast.Attribute) and not (d.func.attr == "get" and _basliklar(d.func.value)):
            _hassaslar(d.func.value, bulunan)
        for a in d.args:
            _hassaslar(a, bulunan)
        for k in d.keywords:
            _anahtar_sozcuk(k, bulunan)
    else:
        for c in ast.iter_child_nodes(d):
            _hassaslar(c, bulunan)


def _anahtar_sozcuk(k, bulunan):
    if k.arg and hassas_ad(k.arg) and not _guvenli(k.value):
        bulunan.append(k.arg)
    else:
        _hassaslar(k.value, bulunan)


def _metin_kurma(d):
    """İleti f-string, +, % ya da .format ile mi kuruluyor?"""
    if isinstance(d, ast.JoinedStr):
        return any(isinstance(v, ast.FormattedValue) for v in d.values)
    if isinstance(d, ast.BinOp) and isinstance(d.op, ast.Add):
        return any(isinstance(x, ast.JoinedStr) or (isinstance(x, ast.Constant) and isinstance(x.value, str))
                   or _metin_kurma(x) for x in (d.left, d.right))
    if isinstance(d, ast.BinOp) and isinstance(d.op, ast.Mod):
        return isinstance(d.left, ast.Constant) and isinstance(d.left.value, str)
    if isinstance(d, ast.Call) and isinstance(d.func, ast.Attribute) and d.func.attr == "format":
        return isinstance(d.func.value, ast.Constant) and isinstance(d.func.value.value, str)
    return False


def _genis(tur):
    if tur is None:
        return True
    if isinstance(tur, ast.Tuple):
        return any(_genis(t) for t in tur.elts)
    return _son_ad(tur) in GENIS


def _sabit_donus(s):
    """`return`, `return None/False/0/""`, `return []/{}/()`: hata "sonuç yok" kılığına girer."""
    if not isinstance(s, ast.Return):
        return False
    v = s.value
    return (v is None or (isinstance(v, ast.Constant) and not v.value)
            or (isinstance(v, (ast.List, ast.Tuple, ast.Set)) and not v.elts) or (isinstance(v, ast.Dict) and not v.keys))


HAFIF_PY = {"int", "float", "json.loads", "os.remove", "os.unlink", "shutil.rmtree"}


def _noktali(d):
    """`os.remove` → "os.remove"; ad ve öznitelik zinciri değilse ""."""
    if isinstance(d, ast.Name):
        return d.id
    if isinstance(d, ast.Attribute):
        on = _noktali(d.value)
        return on + "." + d.attr if on else ""
    return ""


def _hafif_deneme(govde):
    """try gövdesi tek deyim ve o deyim bilinen ayrıştırma/temizlik çağrısıysa adını döner (`int`, `os.remove`…).

    Deyim çağrının kendisi, tek hedefe ataması ya da döndürülmesi olabilir; argümanlarda başka çağrı ya da await
    varsa (asıl iş orada olabilir) boş döner."""
    if len(govde) != 1:
        return ""
    s = govde[0]
    c = s.value if isinstance(s, (ast.Expr, ast.Assign, ast.AnnAssign, ast.Return)) else None
    if not isinstance(c, ast.Call):
        return ""
    ad = _noktali(c.func)
    if ad not in HAFIF_PY:
        return ""
    for a in list(c.args) + [k.value for k in c.keywords]:
        if any(isinstance(x, (ast.Call, ast.Await, ast.Yield, ast.YieldFrom, ast.NamedExpr)) for x in ast.walk(a)):
            return ""
    return ad


GIRIS_FONKSIYONU = {"main", "_main", "cli"}


def _cikiyor(dugum, giris=False):
    """Blok hatayı yukarı taşıyor mu: raise, exit() ya da giriş fonksiyonunda (giris) `return 2`, `return -1` gibi
    sıfır olmayan çıkış kodu. Başka fonksiyonda dönen sayı çıkış kodu değil değerdir."""
    for d in ast.walk(dugum):
        if isinstance(d, ast.Raise):
            return True
        if giris and isinstance(d, ast.Return):
            v = d.value.operand if isinstance(d.value, ast.UnaryOp) and isinstance(d.value.op, ast.USub) else d.value
            if isinstance(v, ast.Constant) and type(v.value) is int and v.value != 0:
                return True
        if isinstance(d, ast.Call) and _son_ad(d.func) in ("exit", "_exit", "quit", "abort"):
            return True
    return False


def py_tara(metin, yol):
    try:
        agac = ast.parse(metin)
    except (SyntaxError, ValueError) as e:
        return [Bulgu(yol, getattr(e, "lineno", 0) or 0, "OKUNAMADI", "Python olarak ayrıştırılamadı")]
    satirlar = metin.splitlines()
    bulgular = set()

    def ekle(bas, son, kod, mesaj):
        if not any(YOKSAY.search(s) for s in satirlar[bas - 1:son]):
            bulgular.add(Bulgu(yol, bas, kod, mesaj))

    hafif = {}  # except düğümünün kimliği → try gövdesindeki tek ayrıştırma/temizlik çağrısının adı
    kapsayan = {}  # except düğümünün kimliği → onu saran en içteki fonksiyonun adı (ast.walk dıştan içe gezer)
    for d in ast.walk(agac):
        if isinstance(d, (ast.FunctionDef, ast.AsyncFunctionDef)):
            kapsayan.update((id(h), d.name) for h in ast.walk(d) if isinstance(h, ast.ExceptHandler))
        if isinstance(d, ast.Try):
            ad = _hafif_deneme(d.body)
            for h in d.handlers:
                hafif[id(h)] = ad

    for d in ast.walk(agac):
        if isinstance(d, ast.ExceptHandler):
            bos = all(isinstance(s, (ast.Pass, ast.Continue)) or _sabit_donus(s)
                      or (isinstance(s, ast.Expr) and isinstance(s.value, ast.Constant) and s.value.value is Ellipsis)
                      for s in d.body)
            if bos and _genis(d.type) and hafif.get(id(d)):
                ekle(d.lineno, d.body[-1].end_lineno, "BILGI", BILGI_MESAJ % hafif[id(d)])
            elif bos and _genis(d.type):
                ekle(d.lineno, d.body[-1].end_lineno, "YUT",
                     "geniş except hatayı yutuyor: logla ve yeniden fırlat ya da istisnayı daralt; "
                     "bilinçliyse satıra `# log-denetle: yoksay <neden>` yaz")
            if not _cikiyor(d, kapsayan.get(id(d)) in GIRIS_FONKSIYONU):
                for s in d.body:
                    for c in ast.walk(s):
                        if (isinstance(c, ast.Call) and _log_turu(c) == "print"
                                and not any(k.arg == "file" for k in c.keywords)):
                            ekle(c.lineno, c.end_lineno, "PRINT",
                                 "hata print ile bildiriliyor: düzeyi yok, stdout'a gider; logger.error ya da file=sys.stderr kullan")
        elif isinstance(d, ast.With):
            for oge in d.items:
                c = oge.context_expr
                if isinstance(c, ast.Call) and _son_ad(c.func) == "suppress" and any(_genis(a) for a in c.args):
                    ekle(d.lineno, d.lineno, "YUT", "suppress(Exception) her hatayı yutuyor: istisnayı daralt; "
                         "bilinçliyse satıra `# log-denetle: yoksay <neden>` yaz")
        elif isinstance(d, ast.Call):
            tur = _log_turu(d)
            if not tur:
                continue
            adlar = []
            for a in d.args:
                _hassaslar(a, adlar)
            for k in d.keywords:
                _anahtar_sozcuk(k, adlar)
            for ad in sorted(set(adlar)):
                ekle(d.lineno, d.end_lineno, "SIR", "hassas adlı değer loga gidiyor: %s (maskele ya da çıkar)" % ad)
            if tur == "logger" and d.args and _metin_kurma(d.args[0]):
                ekle(d.lineno, d.end_lineno, "DUZ",
                     "ileti metin birleştirerek kuruluyor: sabit olay adı yaz, değişkeni alan olarak ver")
    return sorted(bulgular)


# --- javascript / typescript -----------------------------------------------------------------------
def js_maskele(k):
    """Yorum ve dizgi içeriğini boşlukla değiştirir (uzunluk ve satırlar korunur); `${...}` ifadeleri kalır."""
    c, i, n = list(k), 0, len(k)
    yigin = []  # şablon dizgisi içindeki ${ derinlikleri

    def sil(a, b):
        for j in range(a, b):
            if c[j] != "\n":
                c[j] = " "

    def sablon(i):  # i: açılış ` ya da kapanan } sonrası; şablon metnini siler, yeni i döner
        while i < n:
            if k[i] == "\\":
                sil(i, min(i + 2, n)); i += 2
            elif k[i] == "`":
                return i + 1
            elif k.startswith("${", i):
                yigin.append(0)
                return i + 2
            else:
                sil(i, i + 1); i += 1
        return i

    while i < n:
        ch = k[i]
        if k.startswith("//", i):
            j = k.find("\n", i)
            j = n if j < 0 else j
            sil(i, j); i = j
        elif k.startswith("/*", i):
            j = k.find("*/", i + 2)
            j = n if j < 0 else j + 2
            sil(i, j); i = j
        elif ch in "'\"":
            j = i + 1
            while j < n and k[j] != ch and k[j] != "\n":
                j += 2 if k[j] == "\\" else 1
            sil(i + 1, min(j, n)); i = j + 1
        elif ch == "`":
            i = sablon(i + 1)
        elif ch == "{" and yigin:
            yigin[-1] += 1; i += 1
        elif ch == "}" and yigin:
            if yigin[-1] == 0:
                yigin.pop()
                i = sablon(i + 1)
            else:
                yigin[-1] -= 1; i += 1
        else:
            i += 1
    return "".join(c)


def _eslesen(m, ac_konum, ac="(", kapa=")"):
    """m[ac_konum] açılış ayracı; eşleşen kapanışın konumunu döner (yoksa metnin sonu)."""
    derinlik = 0
    for j in range(ac_konum, len(m)):
        if m[j] == ac:
            derinlik += 1
        elif m[j] == kapa:
            derinlik -= 1
            if derinlik == 0:
                return j
    return len(m) - 1


_JS_SABIT = r"(?:'[^'\n]*'|\"[^\"\n]*\"|`[^`$]*`|\d+|true|false|null|undefined)"
JS_BOS_CATCH = re.compile(
    r"\bcatch\s*(?:\([^)]*\))?\s*\{\s*(?:return\b\s*(?:null|undefined|false|void 0|0|''|\"\"|\[\s*\]|\{\s*\})?\s*;?\s*)?\}"
    r"|\.catch\(\s*(?:\(\s*[\w$]*\s*\)|[\w$]+)\s*=>\s*(?:\{\s*\}|null|undefined|void 0)\s*\)"
    r"|\.catch\(\s*function\s*[\w$]*\s*\([^)]*\)\s*\{\s*\}\s*\)")
# try gövdesinin TAMAMI: [atama |return ] bilinen çağrı(argümanında çağrı yok) [.ozellik…] [;]
JS_HAFIF = re.compile(
    r"\s*(?:(?:(?:const|let|var)\s+)?[\w$.]+\s*=(?!=)\s*|return\s+)?"
    r"(?<![\w$.])(JSON\.parse|new\s+URL|parseInt|Number|(?:fs\.)?unlinkSync|(?:fs\.)?rmSync|process\.kill)"
    r"\s*\(([^()]*)\)(?:\.[\w$]+)*\s*;?\s*")
JS_CATCH = re.compile(r"\bcatch\s*(?:\([^)]*\))?\s*\{")
JS_LOG = re.compile(r"(?<![\w$.])((?:[\w$]+\.)*[\w$]+)\.(log|info|warn|error|debug|trace|fatal|child|bind)\s*\(")
JS_AD = re.compile(r"[A-Za-z_$][\w$]*")
JS_GUVENLI = re.compile(r"(?i)\b[\w$]*(?:mask|maske|redact|gizle|hash|boolean)[\w$]*\s*\(")
JS_SABIT_DEGER = re.compile(r"\s*:\s*(?:['\"`\d!]|(?i:[\w$]*(?:mask|maske|redact|gizle|hash|boolean)[\w$]*\s*\())")
JS_UCLU_SABIT = re.compile(r"(?:\s*:\s*[\w$.]+)?\s*\?\s*%s\s*:\s*%s\s*(?=[,})]|$)" % (_JS_SABIT, _JS_SABIT))  # x ? "var" : "yok"
JS_BIRLESTIRME = re.compile(r"['\"`]\s*\+|\+\s*['\"`]|`[^`]*\$\{")


def _js_log_nesnesi(ad):
    son = ad.split(".")[-1]
    if son == "console":
        return "console"
    return "logger" if any(s.lower() in LOG_NESNE for s in _PARCA.findall(son)) else None


def _js_hafif_deneme(m, catch_konum):
    """`catch`ten geriye gidip try gövdesini bulur; gövde tek bir bilinen ayrıştırma/temizlik deyimiyse adını döner."""
    kapa = len(m[:catch_konum].rstrip()) - 1
    if kapa < 0 or m[kapa] != "}":
        return ""
    derinlik, ac = 0, -1
    for j in range(kapa, -1, -1):
        if m[j] == "}":
            derinlik += 1
        elif m[j] == "{":
            derinlik -= 1
            if derinlik == 0:
                ac = j
                break
    if ac < 0 or not re.search(r"(?<![\w$.])try\s*$", m[:ac]):
        return ""
    e = JS_HAFIF.fullmatch(m[ac + 1:kapa])
    if not e or re.search(r"\b(?:await|yield)\b|=>", e.group(2)):
        return ""
    return " ".join(e.group(1).split())


def js_tara(metin, yol):
    m = js_maskele(metin)
    satirlar = metin.splitlines()
    bulgular = set()

    def satir_no(konum):
        return m.count("\n", 0, konum) + 1

    def ekle(bas_konum, son_konum, kod, mesaj, satir=None):
        bas, son = satir_no(bas_konum), satir_no(son_konum)
        if not any(YOKSAY.search(s) for s in satirlar[bas - 1:son]):
            bulgular.add(Bulgu(yol, satir or bas, kod, mesaj))

    for e in JS_BOS_CATCH.finditer(m):
        hafif = "" if m[e.start()] == "." else _js_hafif_deneme(m, e.start())  # `.catch(...)` zinciri hep YUT
        if hafif:
            ekle(e.start(), e.end(), "BILGI", BILGI_MESAJ % hafif)
            continue
        ekle(e.start(), e.end(), "YUT", "catch hatayı yutuyor (boş ya da yalnız sabit döndürüyor): logla ve yeniden "
             "fırlat; bilinçliyse satıra `// log-denetle: yoksay <neden>` yaz")

    for e in JS_CATCH.finditer(m):
        son = _eslesen(m, e.end() - 1, "{", "}")
        govde = m[e.end():son]
        if re.search(r"\bthrow\b|process\.exit|\breject\s*\(", govde):
            continue
        for c in re.finditer(r"\bconsole\.(?:log|info)\s*\(", govde):
            k = e.end() + c.start()
            ekle(k, _eslesen(m, e.end() + c.end() - 1), "PRINT",
                 "hata console.log ile bildiriliyor: düzeyi yok; console.error ya da logger.error kullan")

    for e in JS_LOG.finditer(m):
        tur = _js_log_nesnesi(e.group(1))
        if not tur:
            continue
        ac = e.end() - 1
        kapa = _eslesen(m, ac)
        arg = m[ac + 1:kapa]
        guvenli = [(g.start(), _eslesen(arg, g.end() - 1)) for g in JS_GUVENLI.finditer(arg)]
        adlar = set()
        for a in JS_AD.finditer(arg):
            ad, bas, son = a.group(), a.start(), a.end()
            if not hassas_ad(ad) or any(x <= bas <= y for x, y in guvenli):
                continue
            once, sonra = arg[:bas].rstrip(), arg[son:]
            if once.endswith("!") or once.endswith("typeof") or sonra.startswith(".length"):
                continue
            if re.match(r"\s*(?:===|!==|==|!=)", sonra) or JS_SABIT_DEGER.match(sonra) or JS_UCLU_SABIT.match(sonra):
                continue
            if ad.lower().endswith("headers") and sonra[:1] in (".", "["):  # tek başlık okunuyor, tamamı değil
                continue
            adlar.add(ad)
        for ad in sorted(adlar):
            ekle(e.start(), kapa, "SIR", "hassas adlı değer loga gidiyor: %s (maskele ya da çıkar)" % ad)
        if tur == "logger":
            derinlik, ilk = 0, arg
            for j, ch in enumerate(arg):  # ilk argüman: üst düzey virgüle kadar
                if ch in "([{":
                    derinlik += 1
                elif ch in ")]}":
                    derinlik -= 1
                elif ch == "," and derinlik == 0:
                    ilk = arg[:j]
                    break
            if JS_BIRLESTIRME.search(ilk) and not ilk.lstrip().startswith("{"):
                ekle(e.start(), kapa, "DUZ",
                     "ileti metin birleştirerek kuruluyor: sabit olay adı yaz, değişkeni alan olarak ver")
    return sorted(bulgular)


def kod_tara(metin, yol):
    if yol.endswith(PY_UZANTI):
        return py_tara(metin, yol)
    if yol.endswith(JS_UZANTI):
        return js_tara(metin, yol)
    return []


def dosyalar(yollar):
    for yol in yollar:
        if os.path.isfile(yol):
            yield yol
            continue
        if not os.path.isdir(yol):
            raise FileNotFoundError(yol)
        for kok, klasorler, adlar in os.walk(yol):
            klasorler[:] = sorted(k for k in klasorler if not k.startswith(".") and k not in ATLA_KLASOR)
            for ad in sorted(adlar):
                if ad.endswith(PY_UZANTI + JS_UZANTI) and not TEST_DOSYA.search(ad):
                    yield os.path.join(kok, ad)


# --- log dosyası -----------------------------------------------------------------------------------
ALAN = collections.OrderedDict([
    ("zaman", ("zaman", "ts", "time", "timestamp", "@timestamp")),
    ("düzey", ("duzey", "düzey", "level", "levelname", "severity", "lvl")),
    ("olay", ("olay", "event", "msg", "message")),
])
IZ = ("iz_id", "istek_id", "trace_id", "request_id", "correlation_id", "req_id",
      "izId", "istekId", "traceId", "requestId", "correlationId", "reqId")
DUZEY = {"trace": "trace", "debug": "debug", "info": "info", "bilgi": "info", "notice": "info",
         "warn": "warn", "warning": "warn", "uyari": "warn", "uyarı": "warn",
         "error": "error", "err": "error", "hata": "error",
         "fatal": "fatal", "critical": "fatal", "crit": "fatal", "kritik": "fatal", "alert": "fatal", "emerg": "fatal"}
DUZEY_SAYI = {"pino": {10: "trace", 20: "debug", 30: "info", 40: "warn", 50: "error", 60: "fatal"},
              "python": {10: "debug", 20: "info", 30: "warn", 40: "error", 50: "fatal"}}  # logging modülü
DUZEY_SIRA = ["trace", "debug", "info", "warn", "error", "fatal"]
ZAMAN_BICIM = re.compile(r"^\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}(:\d{2}([.,]\d+)?)?\s*(Z|[+-]\d{2}:?\d{2})$")
MASKELI = re.compile(r"(?i)^[*x•\-.\s]*$|redact|maskel|\*{3}")

EPOSTA = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
TASIYICI = re.compile(r"(?i)\bBearer\s+[A-Za-z0-9._~+/-]{16,}|\beyJ[\w-]{8,}\.eyJ[\w-]{8,}")
TCKN = re.compile(r"(?<![\dA-Za-z])[1-9]\d{10}(?![\dA-Za-z])")
IBAN = re.compile(r"\bTR\d{2}(?: ?\d{4}){5} ?\d{2}\b")
UZUN = re.compile(r"\b(?=[\w-]*\d)(?=[\w-]*[A-Za-z])[\w-]{20,}\b")


def tckn_gecerli(s):
    """11 hane, ilki 0 değil; 10. hane = (tekler*7 − çiftler) mod 10; 11. hane = ilk on hanenin toplamı mod 10."""
    if not re.fullmatch(r"[1-9]\d{10}", s):
        return False
    h = [int(c) for c in s]
    return (sum(h[0:9:2]) * 7 - sum(h[1:8:2])) % 10 == h[9] and sum(h[:10]) % 10 == h[10]


def iban_gecerli(s):
    """ISO 13616 mod-97: ilk dört karakter sona alınır, harfler sayıya (A=10…) çevrilir, kalan 1 olmalı."""
    s = s.replace(" ", "").upper()
    if not re.fullmatch(r"[A-Z]{2}\d{2}[A-Z0-9]{10,30}", s):
        return False
    return int("".join(str(int(c, 36)) for c in s[4:] + s[:4])) % 97 == 1


def _pii_turleri(metin):
    tur = set()
    if EPOSTA.search(metin):
        tur.add("e-posta")
    if TASIYICI.search(metin):
        tur.add("taşıyıcı anahtar")
    if any(tckn_gecerli(x) for x in TCKN.findall(metin)):
        tur.add("TCKN")
    if any(iban_gecerli(x) for x in IBAN.findall(metin)):
        tur.add("IBAN")
    return tur


_CIFT = re.compile(r"""([^\W\d][\w.-]*)(["']?\s*[=:]\s*)("[^"]*"|'[^']*'|[^\s,;&]+)""")  # ad=değer · ad: değer
KISI_AD = {"kullanici", "kullanıcı", "user", "username", "musteri", "müşteri", "customer", "ad", "isim", "name"}
_KISI = re.compile(r"(?i:\b(%s))\s+(?:[A-ZÇĞİÖŞÜ][\w'’-]*\s*)+" % "|".join(sorted(KISI_AD)))


def _metindeki_sirlar(metin):
    """Metne gömülü `parola=…`, `token: …` çiftlerinin ADLARI (değeri maskeli olmayanlar)."""
    return {m.group(1) for m in _CIFT.finditer(metin)
            if hassas_ad(m.group(1)) and not MASKELI.search(m.group(3).strip("\"'"))}


def _sadelestir(metin):
    """Hata anahtarı: değişken kısımlar yer tutucuya çevrilir; hem gruplar hem değerleri çıktıdan uzak tutar.

    Boşluklar tek boşluğa iner (çok satırlı iz özet satırını bölmesin), `ad=değer` çiftinde ve adı sır ya da kişi
    çağrıştıran `ad: değer` çiftinde değer <…> olur, `kullanici Ayse Yilmaz` gibi kişi sözcüğünü izleyen büyük
    harfli sözcükler <…> olur, her rakam dizisi <n> olur, sonuç 60 karakterde kesilir. Öbür `ad: değer` çiftlerine
    dokunulmaz: `ConnectionError: timeout` ile `ConnectionError: refused` ayrı hatalardır.
    Ad-soyadı kalıpla yakalamak mümkün değildir; özet yine de kişisel veri taşıyabilir.
    """
    def cift(m):
        ad, ayrac = m.group(1), m.group(2)
        gizle = "=" in ayrac or hassas_ad(ad) or ad.lower() in KISI_AD
        return ad + ayrac + "<…>" if gizle else m.group()

    metin = EPOSTA.sub("<e-posta>", " ".join(str(metin).split()))
    metin = _KISI.sub(lambda m: m.group(1) + " <…> ", _CIFT.sub(cift, metin))
    metin = UZUN.sub("<uzun>", metin)
    return re.sub(r"\d+", "<n>", metin)[:60].rstrip()


def _gez(nesne, yol="", derinlik=0):
    """(alan yolu, alan adı, değer) üçlüleri; iç içe sözlük ve listeler dahil."""
    if derinlik > 6:
        return
    if isinstance(nesne, dict):
        for k, v in nesne.items():
            tam = "%s.%s" % (yol, k) if yol else str(k)
            yield tam, str(k), v
            if isinstance(v, (dict, list)):
                yield from _gez(v, tam, derinlik + 1)
    elif isinstance(nesne, list):
        for v in nesne:
            if isinstance(v, (dict, list)):
                yield from _gez(v, yol, derinlik + 1)
            else:
                yield yol, "", v


def _ilk(d, adlar):
    for a in adlar:
        if d.get(a) not in (None, ""):
            return d[a]
    return None


def _yerler(satirlar):
    return "satır " + ", ".join(str(s) for s in satirlar[:3]) + ("…" if len(satirlar) > 3 else "")


def log_tara(satirlar, ek_alanlar=(), tekrar_esik=10, bozuk_esik=0.01, yol="-", duzey_olcegi="pino"):
    """(bulgular, özet) döner. özet: satir, bozuk, duzeyler, hata, tekrar [(anahtar, sayı)…]."""
    toplam = bozuk = hata = izsiz = 0
    ilk_bozuk = []
    eksik = collections.defaultdict(list)
    zamansiz, tanimsiz = [], []
    duzeyler = collections.Counter()
    tekrar = collections.Counter()
    tekrar_ilk = {}  # ileti özeti → ilk geçtiği satır
    sirlar = collections.defaultdict(list)
    metin_sir = collections.defaultdict(list)
    pii = collections.defaultdict(list)
    ilk_izsiz = []

    for no, ham in enumerate(satirlar, 1):
        ham = ham.strip()
        if not ham:
            continue
        toplam += 1
        try:
            d = json.loads(ham)
        except ValueError:
            d = None
        if not isinstance(d, dict):
            bozuk += 1
            ilk_bozuk.append(no)
            continue
        for grup, adlar in ALAN.items():
            if _ilk(d, adlar) is None:
                eksik[grup].append(no)
        for ad in ek_alanlar:
            if d.get(ad) in (None, ""):
                eksik[ad].append(no)
        zaman = _ilk(d, ALAN["zaman"])
        if isinstance(zaman, str) and not ZAMAN_BICIM.match(zaman.strip()):
            zamansiz.append(no)
        ham_duzey = _ilk(d, ALAN["düzey"])
        duzey = None
        if ham_duzey is not None:
            duzey = (DUZEY_SAYI[duzey_olcegi].get(ham_duzey) if isinstance(ham_duzey, int)
                     else DUZEY.get(str(ham_duzey).strip().lower()))
            if duzey:
                duzeyler[duzey] += 1
            else:
                tanimsiz.append(no)
        if duzey in ("error", "fatal"):
            hata += 1
            anahtar = _sadelestir(_ilk(d, ALAN["olay"]) or "(olay yok)")
            tekrar[anahtar] += 1
            tekrar_ilk.setdefault(anahtar, no)
            if _ilk(d, IZ) is None:
                izsiz += 1
                ilk_izsiz.append(no)
        for tam, ad, deger in _gez(d):
            if isinstance(deger, (dict, list)) or deger in (None, "", False):
                continue
            if ad and hassas_ad(ad):
                if not (isinstance(deger, str) and MASKELI.search(deger)):
                    sirlar[tam].append(no)
            elif isinstance(deger, str) or (isinstance(deger, int) and deger is not True):  # sayı tipinde TCKN de
                for tur in _pii_turleri(str(deger)):
                    pii[tur].append(no)
                if isinstance(deger, str):
                    for ad in _metindeki_sirlar(deger):
                        metin_sir[(tam, ad)].append(no)

    b = []
    if toplam and bozuk / toplam > bozuk_esik:
        b.append(Bulgu(yol, ilk_bozuk[0], "BICIM", "%d/%d satır (%%%.1f) JSON nesnesi değil: çok satırlı iz ya da düz "
                       "metin ayrı satırlara bölünmüş; sorgulanamaz (%s)" % (bozuk, toplam, 100 * bozuk / toplam, _yerler(ilk_bozuk))))
    for grup, yerler in eksik.items():
        b.append(Bulgu(yol, yerler[0], "EKSIK", "%s alanı %d satırda yok (%s)" % (grup, len(yerler), _yerler(yerler))))
    if zamansiz:
        b.append(Bulgu(yol, zamansiz[0], "ZAMAN", "%d satırda zaman damgası saat dilimsiz ya da ISO 8601 değil: "
                       "UTC ve Z ile yaz (%s)" % (len(zamansiz), _yerler(zamansiz))))
    if tanimsiz:
        b.append(Bulgu(yol, tanimsiz[0], "DUZEY", "%d satırda tanınmayan düzey: debug/info/warn/error/fatal kullan (%s)"
                       % (len(tanimsiz), _yerler(tanimsiz))))
    if izsiz:
        b.append(Bulgu(yol, ilk_izsiz[0], "IZSIZ", "%d/%d hata satırında iz/istek kimliği yok: hatayı isteğe "
                       "bağlayamazsın (%s)" % (izsiz, hata, _yerler(ilk_izsiz))))
    sirali = tekrar.most_common()
    for anahtar, sayi in sirali:
        if sayi >= tekrar_esik:
            b.append(Bulgu(yol, tekrar_ilk[anahtar], "TEKRAR", "aynı hata %d kez, ilki bu satırda: %s (alarm var mı, yeniden deneme "
                           "fırtınası mı?)" % (sayi, anahtar)))
    for tam, yerler in sorted(sirlar.items()):
        b.append(Bulgu(yol, yerler[0], "SIR", "hassas adlı alan dolu: %s, %d satır (%s)" % (tam, len(yerler), _yerler(yerler))))
    for (tam, ad), yerler in sorted(metin_sir.items()):
        b.append(Bulgu(yol, yerler[0], "SIR", "metne gömülü hassas ad: %s alanında `%s=…`, %d satır (%s): değeri loga yazma"
                       % (tam, ad, len(yerler), _yerler(yerler))))
    for tur, yerler in sorted(pii.items()):
        b.append(Bulgu(yol, yerler[0], "PII", "değerde %s görünüyor: %d satır (%s)" % (tur, len(yerler), _yerler(yerler))))
    ozet = {"satir": toplam, "bozuk": bozuk, "duzeyler": dict(duzeyler), "hata": hata, "tekrar": sirali[:5]}
    return b, ozet


# --- komut satırı ----------------------------------------------------------------------------------
def _yaz(bulgular):
    for b in bulgular:
        print("%s:%d  %-9s %s" % (b.yol, b.satir, b.kod, b.mesaj))


OZET_ESIK, OZET_ORNEK = 10, 3  # kural bundan çok tekrarlıyorsa ilk OZET_ORNEK satırı basılır, kalanı sayılır
OZETLENMEZ = {"SIR", "OKUNAMADI"}  # her sır satırı ve her okunamayan dosya ayrı görünür
KOK_NEDEN = {
    "DUZ": "çoğu zaman tek karardır: logger yalnız metin alıyorsa satırları tek tek düzeltme, logger'ı "
           "yapılandır ya da alan alan bir sarmalayıcı ekle",
    "YUT": "aynı kalıp (temizlik, varsayılana düşme) tekrarlıyorsa ortak bir yardımcıda topla ya da bilinçli "
           "olanlara `log-denetle: yoksay <neden>` yaz",
    "PRINT": "komut satırı aracıysa hata iletilerini tek yerden stderr'e yaz",
}


def _yaz_ozetli(bulgular):
    """Kod kipinin çıktısı: çok tekrarlayan kuralı özetler, BILGI satırlarını yalnız sayar. Basılmayan satır sayısını döner."""
    say = collections.Counter(b.kod for b in bulgular)
    dosya = collections.defaultdict(set)
    for b in bulgular:
        dosya[b.kod].add(b.yol)
    basilan = collections.Counter()
    for b in bulgular:
        basilan[b.kod] += 1
        if b.kod == "BILGI" or (b.kod not in OZETLENMEZ and say[b.kod] > OZET_ESIK and basilan[b.kod] > OZET_ORNEK):
            continue
        _yaz([b])
    gizli = 0
    for kod, n in sorted(say.items()):
        if kod == "BILGI":
            gizli += n
        elif kod not in OZETLENMEZ and n > OZET_ESIK:
            gizli += n - OZET_ORNEK
            print("  … %s: ve %d yerde daha (toplam %d, %d dosya): %s" % (kod, n - OZET_ORNEK, n, len(dosya[kod]), KOK_NEDEN[kod]))
    return gizli


def main(argv=None):
    p = argparse.ArgumentParser(description="Kaynak kodda ve log dosyasında loglama denetimi.")
    alt = p.add_subparsers(dest="kip", required=True)
    k = alt.add_parser("kod", help="kaynak kodu tara")
    k.add_argument("yol", nargs="+")
    k.add_argument("--hepsi", action="store_true", help="özetleme: her bulguyu ve BILGI satırlarını tek tek bas")
    g = alt.add_parser("log", help="JSON satırlı log dosyasını oku")
    g.add_argument("dosya", help="dosya yolu ya da - (stdin)")
    g.add_argument("--alanlar", default="", help="her satırda zorunlu ek alanlar, virgüllü")
    g.add_argument("--tekrar", type=int, default=10, help="aynı hata kaç kez görülürse bulgu (varsayılan 10)")
    g.add_argument("--bozuk-esik", type=float, default=0.01, help="ayrıştırılamayan satır oranı eşiği (varsayılan 0.01)")
    g.add_argument("--duzey-olcegi", choices=sorted(DUZEY_SAYI), default="pino",
                   help="sayısal düzeyin ölçeği: pino (30 info, 50 error; varsayılan) ya da python (20 info, 40 error)")
    a = p.parse_args(argv)

    if a.kip == "kod":
        bulgular, sayi = [], 0
        try:
            for yol in dosyalar(a.yol):
                sayi += 1
                with open(yol, encoding="utf-8", errors="replace") as f:
                    bulgular += kod_tara(f.read(), yol)
        except OSError as e:
            print("okunamadı: %s" % e, file=sys.stderr)
            return 2
        gizli = 0
        if a.hepsi:
            _yaz(bulgular)
        else:
            gizli = _yaz_ozetli(bulgular)
        say = collections.Counter(b.kod for b in bulgular)
        print("%d dosya · %s%s" % (sayi, " · ".join("%s %d" % kv for kv in sorted(say.items())) or "bulgu yok",
                                   " · %d satır özetlendi (tam liste: --hepsi)" % gizli if gizli else ""))
        if any(b.kod not in ("OKUNAMADI", "BILGI") for b in bulgular):
            return 1
        return 2 if say["OKUNAMADI"] else 0

    ek = [x.strip() for x in a.alanlar.split(",") if x.strip()]
    try:
        f = sys.stdin if a.dosya == "-" else open(a.dosya, encoding="utf-8", errors="replace")
        with f:
            bulgular, ozet = log_tara(f, ek, a.tekrar, a.bozuk_esik, a.dosya, a.duzey_olcegi)
    except OSError as e:
        print("okunamadı: %s" % e, file=sys.stderr)
        return 2
    if not ozet["satir"]:
        print("HATA: log boş (0 satır): denetlenecek bir şey yok, yanlış dosya ya da boş süzme olabilir", file=sys.stderr)
        return 2
    print("%d satır · %d ayrıştırılamadı · %d hata satırı" % (ozet["satir"], ozet["bozuk"], ozet["hata"]))
    print("düzey: " + (" · ".join("%s %d" % (d, ozet["duzeyler"][d]) for d in DUZEY_SIRA if d in ozet["duzeyler"]) or "yok"))
    for anahtar, sayi in ozet["tekrar"]:
        print("  %5d×  %s" % (sayi, anahtar))
    _yaz(bulgular)
    print("%d bulgu" % len(bulgular) if bulgular else "bulgu yok")
    if ozet["tekrar"]:
        print("Not: ileti özetleri kişisel veri içerebilir; çıktıyı rapora ya da başka modele taşımadan önce temizle.")
    return 1 if bulgular else 0


if __name__ == "__main__":
    sys.exit(main())
