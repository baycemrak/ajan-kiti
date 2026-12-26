#!/usr/bin/env python3
"""Skill'lerin beklediği dış depoları sabit commit'te klonlar. macOS, Linux ve Windows'ta aynı betik.

  python3 araclar/dis_araclar.py                    # PLAN: ne, nereye, boyut, lisans; hiçbir şey yapmaz
  python3 araclar/dis_araclar.py --kur earshot …    # klonla, sabit commit'e geç, doğrula
  python3 araclar/dis_araclar.py --kur hepsi
  python3 araclar/dis_araclar.py --kontrol          # klonlar ve sistem programları yerinde mi

Yalnız `git init` + `git fetch --depth 1 <commit>` + `git checkout` yapar. Klonlanan deponun hiçbir betiğini,
`npm install` ya da `pip install` adımını çalıştırmaz; sonraki adımı ekrana yazar, kararı sana bırakır.
Var olan klasöre dokunmaz. Kök: AJAN_KITI_DIS_DEPOLAR (varsayılan ~/.config/ajan-kiti/dis-depolar).
Tablo: araclar/dis-araclar.tsv; adresler https:// olmalıdır. Çıkış: 0 tam, 1 eksik ya da hata, 2 girdi hatası.
"""
import argparse
import os
import pathlib
import re
import shutil
import stat
import subprocess
import sys

TABLO = pathlib.Path(__file__).resolve().parent / "dis-araclar.tsv"
SUTUNLAR = ("ad", "url", "commit", "lisans", "uyari", "skill", "boyut", "sonraki")
SISTEM = "mac" if sys.platform == "darwin" else "win" if sys.platform == "win32" else "linux"

# Sistem programı: (ad, kim ister, {sistem: kurma komutu}). Betik bunları kurmaz, yalnız komutu yazar.
PROGRAMLAR = [
    ("git", "bu betik", {"mac": "xcode-select --install", "linux": "sudo apt install git", "win": "winget install Git.Git"}),
    ("node", "hyperframes, remotion-rehberi, video-shotcraft, lemo-opuscar",
     {"mac": "brew install node (22.19+ gerekir)",
      "linux": "sudo apt install nodejs npm (22.19+ gerekir; kurduktan sonra node --version ile bak, eskiyse nodejs.org)",
      "win": "winget install OpenJS.NodeJS.LTS (22.19+ gerekir)"}),
    ("ffmpeg", "video ve ses skill'leri",
     {"mac": "brew install ffmpeg", "linux": "sudo apt install ffmpeg", "win": "winget install Gyan.FFmpeg"}),
    ("whisper-cli", "dudak-senkronu, video-use, yt-chapters",
     {"mac": "brew install whisper-cpp", "linux": "kaynaktan derle: https://github.com/ggml-org/whisper.cpp",
      "win": "hazır sürüm: https://github.com/ggml-org/whisper.cpp/releases"}),
    ("magick", "hyperframes-cli",
     {"mac": "brew install imagemagick", "linux": "sudo apt install imagemagick (sürüm 7 değilse komut adı convert'tir)",
      "win": "winget install ImageMagick.ImageMagick"}),
    ("blender", "blender-3d, yonetmen",
     {"mac": "brew install --cask blender", "linux": "sudo snap install blender --classic",
      "win": "winget install BlenderFoundation.Blender"}),
    ("c++", "cizgi-film-motoru",
     {"mac": "xcode-select --install", "linux": "sudo apt install g++",
      "win": "motor Windows'ta derlenmez; WSL içinde: sudo apt install g++"}),
    ("pkg-config", "cizgi-film-motoru", {"mac": "brew install cairo pkg-config", "linux": "sudo apt install libcairo2-dev pkg-config",
                                         "win": "motor Windows'ta derlenmez; WSL içinde: sudo apt install libcairo2-dev pkg-config"}),
]
CAIRO_KUR = PROGRAMLAR[-1][2]  # Cairo kitaplığı pkg-config ile aynı komutla gelir (motorun kendi hata iletisindeki komut)
MAC_BLENDER = "/Applications/Blender.app/Contents/MacOS/Blender"
NODE_EN_AZ = (22, 19)  # HyperFrames'in istediği en küçük sürüm (skills/video/hyperframes/SKILL.md)


class GirdiHatasi(Exception):
    pass


def kok():
    yol = os.environ.get("AJAN_KITI_DIS_DEPOLAR")
    return pathlib.Path(yol).expanduser() if yol else pathlib.Path.home() / ".config" / "ajan-kiti" / "dis-depolar"


def tablo_oku(yol, yerel_url=False):
    try:
        satirlar = pathlib.Path(yol).read_text(encoding="utf-8").splitlines()
    except OSError as e:
        raise GirdiHatasi("tablo okunamadı: %s" % e)
    araclar = {}
    for no, satir in enumerate(satirlar, 1):
        if not satir.strip() or satir.startswith("#"):
            continue
        alan = satir.split("\t")
        if len(alan) != len(SUTUNLAR):
            raise GirdiHatasi("%s satır %d: %d sütun olmalı, %d var" % (yol, no, len(SUTUNLAR), len(alan)))
        a = dict(zip(SUTUNLAR, (x.strip() for x in alan)))
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", a["ad"]):
            raise GirdiHatasi("%s satır %d: geçersiz ad %r" % (yol, no, a["ad"]))
        if not re.fullmatch(r"[0-9a-f]{40}", a["commit"]):
            raise GirdiHatasi("%s satır %d (%s): commit tam 40 haneli olmalı, %r değil" % (yol, no, a["ad"], a["commit"]))
        # Yalnız https: file://, ssh, git:// ve ext:: gibi adresler yerel dosya okutabilir ya da komut çalıştırabilir.
        if not (a["url"].startswith("https://") or (yerel_url and a["url"].startswith("file://"))):
            raise GirdiHatasi("%s satır %d (%s): adres https:// ile başlamalı, %r değil" % (yol, no, a["ad"], a["url"]))
        if a["ad"] in araclar:
            raise GirdiHatasi("%s satır %d: %s iki kez yazılmış" % (yol, no, a["ad"]))
        araclar[a["ad"]] = a
    if not araclar:
        raise GirdiHatasi("tablo boş: %s" % yol)
    return araclar


def git(*a, cwd=None):
    # Kimlik sorusu sorulmaz: ölü ya da özel bir adres betiği bekletmesin.
    return subprocess.run(["git", *a], cwd=str(cwd) if cwd else None, capture_output=True, text=True,
                          encoding="utf-8", errors="replace", env=dict(os.environ, GIT_TERMINAL_PROMPT="0"))


def durum(arac):
    """('yok' | 'tamam' | 'farkli', açıklama)"""
    hedef = kok() / arac["ad"]
    if hedef.is_symlink() and not hedef.exists():
        return "farkli", "hedefi olmayan (kırık) sembolik bağ"
    if not hedef.exists():
        return "yok", ""
    if not (hedef / ".git").exists():
        return "farkli", "git deposu değil"
    s = git("rev-parse", "HEAD", cwd=hedef)
    bas = s.stdout.strip()
    if s.returncode != 0 or not bas:
        return "farkli", "commit okunamadı (yarım kalmış klon olabilir)"
    return ("tamam", bas) if bas == arac["commit"] else ("farkli", "kurulu %s, tablo %s" % (bas, arac["commit"]))


def node_surumu(yol):
    """node --version çıktısı ('v22.19.0') ve (22, 19) ikilisi; okunamazsa ikili None."""
    try:
        cikti = subprocess.run([yol, "--version"], capture_output=True, text=True, encoding="utf-8", errors="replace",
                               timeout=20).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return "", None
    m = re.match(r"v?(\d+)\.(\d+)", cikti)
    return cikti, (int(m.group(1)), int(m.group(2))) if m else None


def cairo_var(pkg_config):
    """pkg-config Cairo'yu buluyor mu. Motor derlerken ayrıca bilinen köklere de bakar; burada yalnız pkg-config sorulur."""
    try:
        return subprocess.run([pkg_config, "--exists", "cairo"], capture_output=True, timeout=20).returncode == 0
    except (OSError, subprocess.SubprocessError):
        return False


def sonraki(arac):
    return arac["sonraki"].replace("{yol}", str(kok() / arac["ad"]))


def plan(araclar):
    print("PLAN: hiçbir şey klonlanmadı. Kök: %s\n" % kok())
    for a in araclar.values():
        d, aciklama = durum(a)
        print("%s  [%s]" % (a["ad"], {"yok": "kurulu değil", "tamam": "kurulu", "farkli": "FARKLI: " + aciklama}[d]))
        print("  kaynak : %s @ %s" % (a["url"], a["commit"]))
        print("  hedef  : %s" % (kok() / a["ad"]))
        print("  boyut  : %s" % a["boyut"])
        print("  lisans : %s" % a["lisans"])
        if a["uyari"]:
            print("  DİKKAT : %s" % a["uyari"])
        print("  isteyen: %s" % a["skill"])
        print("  sonra  : %s\n" % sonraki(a))
    print("Kurmak için: python3 araclar/dis_araclar.py --kur <ad> …  (ya da --kur hepsi). Klonlanan deponun betikleri")
    print("çalıştırılmaz; 'sonra' satırındaki adımı okuyup kendin atarsın. Durum: --kontrol")
    return 0


def _yazilabilir_yap_sil(islev, yol, _):
    os.chmod(yol, stat.S_IWRITE)  # Windows: .git içindeki salt okunur nesneler
    islev(yol)


def kur_bir(a):
    hedef = kok() / a["ad"]
    d, aciklama = durum(a)
    if d == "tamam":
        print("%s: zaten kurulu, commit tutuyor (%s)" % (a["ad"], hedef))
        return True
    if d == "farkli":
        print("HATA %s: %s var ama beklenen değil (%s). Klasöre dokunulmadı; taşı ya da sil, sonra yeniden dene."
              % (a["ad"], hedef, aciklama), file=sys.stderr)
        return False
    try:
        hedef.parent.mkdir(parents=True, exist_ok=True)
    except OSError as e:
        print("HATA %s: kök klasör açılamadı: %s" % (a["ad"], e), file=sys.stderr)
        return False
    # --template= : hazır kanca (hook) şablonu kopyalanmaz.
    adimlar = [(("init", "-q", "--template=", str(hedef)), None),
               (("remote", "add", "origin", a["url"]), hedef),
               (("fetch", "-q", "--depth", "1", "--no-tags", "origin", a["commit"]), hedef),
               (("checkout", "-q", "--detach", "FETCH_HEAD"), hedef)]
    for arg, cwd in adimlar:
        s = git(*arg, cwd=cwd)
        if s.returncode != 0:
            # Klasörü bu çalıştırma açtıysa içinde yalnız yarım klon var: geri alınır. git init klasörü hiç
            # açamadıysa (kök yazılamıyor) silinecek bir şey yoktur; git'in kendi hatası yine yazılır.
            silindi = ""
            if hedef.is_dir() and not hedef.is_symlink():
                shutil.rmtree(str(hedef), onerror=_yazilabilir_yap_sil)
                silindi = ", yarım klon silindi"
            print("HATA %s: git %s başarısız%s.\n  %s"
                  % (a["ad"], arg[0], silindi, (s.stderr.strip() or s.stdout.strip()).replace("\n", "\n  ")), file=sys.stderr)
            return False
    bas = git("rev-parse", "HEAD", cwd=hedef).stdout.strip()
    if bas != a["commit"]:
        print("HATA %s: klonlanan commit %s, tablo %s. Klasör bırakıldı, kullanma: %s"
              % (a["ad"], bas or "okunamadı", a["commit"], hedef), file=sys.stderr)
        return False
    print("%s: kuruldu → %s @ %s" % (a["ad"], hedef, bas))
    if a["uyari"]:
        print("  DİKKAT : %s" % a["uyari"])
    print("  sonra  : %s" % sonraki(a))
    return True


def kur(araclar, adlar):
    if adlar == ["hepsi"]:
        adlar = list(araclar)
    bilinmeyen = [n for n in adlar if n not in araclar]
    if bilinmeyen:
        raise GirdiHatasi("tabloda yok: %s (olanlar: %s)" % (", ".join(bilinmeyen), ", ".join(araclar)))
    if not shutil.which("git"):
        print("HATA: git bulunamadı. Kur: %s" % PROGRAMLAR[0][2][SISTEM], file=sys.stderr)
        return 1
    # Hepsi denenir; biri başarısızsa çıkış 1.
    return 0 if all([kur_bir(araclar[n]) for n in adlar]) else 1


def kontrol(araclar):
    eksik = 0
    print("Dış depolar (%s):" % kok())
    for a in araclar.values():
        d, aciklama = durum(a)
        if d == "tamam":
            print("  TAMAM  %s @ %s" % (a["ad"], aciklama))
            continue
        eksik += 1
        if d == "yok":
            print("  EKSİK  %s (isteyen: %s) → python3 araclar/dis_araclar.py --kur %s" % (a["ad"], a["skill"], a["ad"]))
        else:
            print("  FARKLI %s: %s" % (a["ad"], aciklama))
    print("Sistem programları:")
    print("  TAMAM  python %s" % sys.version.split()[0])
    for ad, isteyen, komut in PROGRAMLAR:
        yol = shutil.which(ad) or (MAC_BLENDER if ad == "blender" and os.path.exists(MAC_BLENDER) else None)
        if yol and ad == "node" and (node_surumu(yol)[1] or (0, 0)) < NODE_EN_AZ:
            eksik += 1
            print("  ESKİ   node (%s): sürüm %s; %d.%d+ gerekir (isteyen: %s) → %s"
                  % (yol, node_surumu(yol)[0] or "okunamadı", NODE_EN_AZ[0], NODE_EN_AZ[1], isteyen, komut[SISTEM]))
        elif yol:
            print("  TAMAM  %s (%s)" % (ad, yol))
        else:
            eksik += 1
            print("  EKSİK  %s (isteyen: %s) → %s" % (ad, isteyen, komut[SISTEM]))
    pkg_config = shutil.which("pkg-config")
    if not pkg_config:
        print("  ATLANDI cairo (pkg-config yok, bakılamadı)")
    elif cairo_var(pkg_config):
        print("  TAMAM  cairo (pkg-config)")
    else:
        eksik += 1
        print("  EKSİK  cairo (isteyen: cizgi-film-motoru) → %s" % CAIRO_KUR[SISTEM])
    print("Kontrol: %s" % ("tam." if not eksik else "%d eksik, eski ya da farklı. Bu betik sistem programı kurmaz; komutu kendin çalıştır." % eksik))
    return 1 if eksik else 0


def main(argv=None):
    for akis in (sys.stdout, sys.stderr):  # Windows konsolu Türkçe harfte çökmesin
        if hasattr(akis, "reconfigure"):
            akis.reconfigure(encoding="utf-8", errors="replace")
    p = argparse.ArgumentParser(description="Skill'lerin beklediği dış depoları sabit commit'te klonlar.")
    kip = p.add_mutually_exclusive_group()
    kip.add_argument("--kur", nargs="+", metavar="AD", help="klonlanacak araçlar ya da 'hepsi'")
    kip.add_argument("--kontrol", action="store_true", help="klonlar ve sistem programları yerinde mi")
    p.add_argument("--tablo", help="bildirim tablosu (varsayılan: araclar/dis-araclar.tsv)")
    p.add_argument("--yerel-url-test", action="store_true",
                   help="YALNIZ TEST: tabloda file:// adresine izin verir; yalnız --tablo ile birlikte kabul edilir")
    a = p.parse_args(argv)
    try:
        if a.yerel_url_test and not a.tablo:
            raise GirdiHatasi("--yerel-url-test yalnız testler içindir ve --tablo ile birlikte verilir")
        araclar = tablo_oku(a.tablo or TABLO, a.yerel_url_test)
        if a.kur:
            return kur(araclar, a.kur)
        return kontrol(araclar) if a.kontrol else plan(araclar)
    except GirdiHatasi as e:
        print("HATA: %s" % e, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
