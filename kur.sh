#!/usr/bin/env bash
# ajan-kiti kurulumu (macOS/Linux/WSL). Windows için kur.ps1.
# Skill'leri ve Claude alt ajanlarını symlink'ler, ortak ilkeleri her Claude hesabının CLAUDE.md'sine
# ve Codex'in AGENTS.md'sine işaretli blok olarak yazar. Tekrar çalıştırmak güvenlidir.
set -euo pipefail

KIT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PAKETLER="cekirdek,tasarim,seo,youtube,video"
CLAUDE_DIZINLERI=""
CODEX="oto"
# Codex ~/.codex/skills ve ~/.agents/skills'i birlikte okur; ikisine kurmak her skill'i iki kez gösterir.
CODEX_DIZIN="$HOME/.codex/skills"
MOD="kur"
BASLA="<!-- ajan-kiti:basla -->"
BITIR="<!-- ajan-kiti:bitir -->"

kullanim() {
  cat <<EOF
Kullanım: bash kur.sh [seçenekler]
  --paket cekirdek,tasarim,seo,youtube,video  Kurulacak paketler (varsayılan: hepsi)
  --claude "DIZIN:DIZIN"         Claude yapılandırma dizinleri, ":" ile ayrılmış
                                 (varsayılan: \$CLAUDE_CONFIG_DIR varsa o, yoksa ~/.claude)
  --codex / --codex-yok          Codex'e kur / kurma (varsayılan: ~/.codex ya da codex komutu varsa)
  --codex-dizin DIZIN            Codex skill dizini (varsayılan: ~/.codex/skills)
  --kaldir                       Kitin oluşturduğu bağlantıları ve blokları kaldır
  --kontrol                      Yalnız skill dosyalarını doğrula, hiçbir şey kurma
  --bulut                        Bulut oturumu: skill+ajanları ~/.claude'a bağla, ilkeleri stdout'a yaz
EOF
}

while [ $# -gt 0 ]; do
  case "$1" in
    --paket) PAKETLER="$2"; shift 2 ;;
    --claude) CLAUDE_DIZINLERI="$2"; shift 2 ;;
    --codex) CODEX="evet"; shift ;;
    --codex-yok) CODEX="hayir"; shift ;;
    --codex-dizin) CODEX_DIZIN="$2"; shift 2 ;;
    --kaldir) MOD="kaldir"; shift ;;
    --kontrol) MOD="kontrol"; shift ;;
    --bulut) MOD="bulut"; shift ;;
    -h|--help) kullanim; exit 0 ;;
    *) echo "Bilinmeyen seçenek: $1" >&2; kullanim; exit 2 ;;
  esac
done

case "$(uname -s)" in
  MINGW*|MSYS*|CYGWIN*) echo "Windows algılandı: PowerShell'de ajan-kiti\\kur.ps1 kullan (Git Bash symlink yerine kopya üretir)." >&2; exit 1 ;;
esac

skill_dizinleri() {
  local p d
  for p in ${PAKETLER//,/ }; do
    [ -d "$KIT/skills/$p" ] || { echo "Paket yok: $p" >&2; exit 2; }
    for d in "$KIT/skills/$p"/*/; do if [ -f "$d/SKILL.md" ]; then echo "${d%/}"; fi; done
  done
}

kontrol() {
  local hata=0 d ad adlar=" "
  while IFS= read -r d; do
    ad="$(basename "$d")"
    if [ "$(head -1 "$d/SKILL.md")" != "---" ]; then echo "HATA $ad: frontmatter yok"; hata=1; continue; fi
    [ "$(awk '/^name:/{print $2; exit}' "$d/SKILL.md")" = "$ad" ] || { echo "HATA $ad: name klasör adıyla aynı değil"; hata=1; }
    [[ "$ad" =~ ^[a-z0-9]+(-[a-z0-9]+)*$ ]] || { echo "HATA $ad: ad yalnız küçük harf/rakam/tire olmalı"; hata=1; }
    grep -q '^description:' "$d/SKILL.md" || { echo "HATA $ad: description yok"; hata=1; }
    case "$adlar" in *" $ad "*) echo "HATA $ad: aynı adlı iki skill"; hata=1 ;; esac
    adlar="$adlar$ad "
  done < <(skill_dizinleri)
  # PyYAML varsa frontmatter'ı gerçekten ayrıştır (tırnak/iki nokta hatalarını yakalar).
  if command -v python3 >/dev/null 2>&1 && python3 -c 'import yaml' 2>/dev/null; then
    skill_dizinleri | python3 -c '
import sys, yaml
bad = 0
for d in sys.stdin.read().splitlines():
    try:
        fm = yaml.safe_load(open(d + "/SKILL.md", encoding="utf-8").read().split("---", 2)[1])
        desc = fm.get("description")
        assert isinstance(desc, str) and 0 < len(desc) <= 1024, "description boş ya da 1024 karakterden uzun"
    except Exception as e:
        print("HATA", d.rsplit("/", 1)[1] + ":", e); bad = 1
sys.exit(bad)' || hata=1
  fi
  [ "$hata" -eq 0 ] && echo "Kontrol: $(skill_dizinleri | wc -l | tr -d ' ') skill geçerli."
  return "$hata"
}

# Bağlantı bu kite ya da başka bir konumdaki ajan-kiti kopyasına mı gidiyor (kit taşındıysa eski bağlantılar)?
bizim_mi() {
  case "$(readlink "$1")" in "$KIT"/*|*/ajan-kiti/skills/*|*/ajan-kiti/agents/*) return 0 ;; esac
  return 1
}

# Hedef yoksa ya da kitin (eski konumu dahil) bağlantısıysa bağlar; kullanıcının kendi dosyasına dokunmaz.
bagla() {
  local kaynak="$1" hedef="$2"
  if [ -L "$hedef" ]; then
    if bizim_mi "$hedef"; then rm "$hedef"; else echo "  atlandı (başka bağlantı var): $hedef"; return 0; fi
  elif [ -e "$hedef" ]; then
    echo "  atlandı (kullanıcıya ait dosya var): $hedef"; return 0
  fi
  ln -s "$kaynak" "$hedef"
}

# Kitten çıkarılmış skill/ajanların bıraktığı kırık bağlantıları siler.
kirik_baglantilari_temizle() {
  local dizin="$1" h
  [ -d "$dizin" ] || return 0
  for h in "$dizin"/*; do
    [ -L "$h" ] && [ ! -e "$h" ] || continue
    if bizim_mi "$h"; then rm "$h"; echo "  kırık bağlantı silindi: $h"; fi
  done
}

baglantilari_kaldir() {
  local dizin="$1" h
  [ -d "$dizin" ] || return 0
  for h in "$dizin"/*; do
    [ -L "$h" ] || continue
    if bizim_mi "$h"; then rm "$h"; fi
  done
}

# Dosyadaki eski bloğu siler; içerik verilirse yeni bloğu sona ekler. Bloğun dışına dokunmaz.
blok_yaz() {
  local dosya="$1" icerik="${2:-}" gecici
  mkdir -p "$(dirname "$dosya")"
  touch "$dosya"
  gecici="$(mktemp)"
  # Bloğu çıkar ve sondaki boş satırları kırp (tekrar kurulumda boşluk birikmesin).
  awk -v b="$BASLA" -v e="$BITIR" '$0==b{s=1;next} $0==e{s=0;next} s{next} {l[++n]=$0}
    END{while(n>0 && l[n]=="") n--; for(i=1;i<=n;i++) print l[i]}' "$dosya" > "$gecici"
  if [ -n "$icerik" ]; then
    {
      [ -s "$gecici" ] && echo
      echo "$BASLA"
      echo "<!-- Bu blok ajan-kiti/kur tarafından yönetilir; elle değişiklik sonraki kurulumda silinir. Kaynak: $KIT/global/DISIPLIN.md + AGENTS.md -->"
      echo "$icerik"
      echo "$BITIR"
    } >> "$gecici"
  fi
  cat "$gecici" > "$dosya"
  rm "$gecici"
  [ -s "$dosya" ] || rm "$dosya"
}

claude_kur() {
  local c="$1" d a
  mkdir -p "$c/skills" "$c/agents"
  kirik_baglantilari_temizle "$c/skills"
  kirik_baglantilari_temizle "$c/agents"
  while IFS= read -r d; do bagla "$d" "$c/skills/$(basename "$d")"; done < <(skill_dizinleri)
  for a in "$KIT"/agents/claude/*.md; do bagla "$a" "$c/agents/$(basename "$a")"; done
}

claude_dizinleri() {
  if [ -n "$CLAUDE_DIZINLERI" ]; then printf '%s\n' "$CLAUDE_DIZINLERI" | tr ':' '\n'; return; fi
  # Yerel Claude Code tüm masaüstü hesaplarında (ana/ikinci/üçüncü) aynı ~/.claude'u kullanır;
  # ~/.claude-* klasörleri masaüstü profilleri ya da başka araçlardır (2026-10-23 gözlemi).
  echo "${CLAUDE_CONFIG_DIR:-$HOME/.claude}"
}

codex_var_mi() {
  case "$CODEX" in evet) return 0 ;; hayir) return 1 ;; esac
  [ -d "$HOME/.codex" ] || command -v codex >/dev/null 2>&1
}

case "$MOD" in
  kontrol)
    kontrol
    exit $? ;;
  bulut)
    kontrol >/dev/null || { echo "ajan-kiti: skill kontrolü başarısız" >&2; exit 1; }
    claude_kur "${CLAUDE_CONFIG_DIR:-$HOME/.claude}" >&2
    cat "$KIT/global/DISIPLIN.md"; echo; cat "$KIT/global/AGENTS.md"
    exit 0 ;;
  kur)
    kontrol || exit 1 ;;
esac

ILKELER="$(cat "$KIT/global/DISIPLIN.md"; echo; cat "$KIT/global/AGENTS.md")"

while IFS= read -r c; do
  if [ "$MOD" = "kaldir" ]; then
    baglantilari_kaldir "$c/skills"
    baglantilari_kaldir "$c/agents"
    [ -f "$c/CLAUDE.md" ] && blok_yaz "$c/CLAUDE.md"
    echo "Claude: kaldırıldı → $c"
  else
    claude_kur "$c"
    blok_yaz "$c/CLAUDE.md" "$ILKELER"
    echo "Claude: kuruldu → $c"
  fi
done < <(claude_dizinleri)

if codex_var_mi; then
  if [ "$MOD" = "kaldir" ]; then
    baglantilari_kaldir "$CODEX_DIZIN"
    [ -f "$HOME/.codex/AGENTS.md" ] && blok_yaz "$HOME/.codex/AGENTS.md"
    echo "Codex: kaldırıldı"
  else
    mkdir -p "$CODEX_DIZIN"
    kirik_baglantilari_temizle "$CODEX_DIZIN"
    while IFS= read -r d; do bagla "$d" "$CODEX_DIZIN/$(basename "$d")"; done < <(skill_dizinleri)
    blok_yaz "$HOME/.codex/AGENTS.md" "$ILKELER"
    echo "Codex: kuruldu → $CODEX_DIZIN, ~/.codex/AGENTS.md"
  fi
else
  echo "Codex bulunamadı; atlandı (zorlamak için --codex)."
fi

if [ "$MOD" = "kur" ]; then
  echo "Bitti. Açık oturumları yeniden başlat. Güncelleme: git pull && bash \"$KIT/kur.sh\""
fi
