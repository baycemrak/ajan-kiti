#!/usr/bin/env bash
# ajan-kiti kurulumu (macOS/Linux/WSL). Windows için kur.ps1.
# Skill'leri ve Claude alt ajanlarını symlink'ler, ortak ilkeleri her Claude hesabının CLAUDE.md'sine
# ve Codex'in AGENTS.md'sine işaretli blok olarak yazar; Antigravity'ye skill'leri bağlar ve kuralları,
# alt ajanları, MCP'yi tek bir eklentiye (~/.gemini/config/plugins/ajan-kiti) üretir. Tekrar çalıştırmak güvenlidir.
set -euo pipefail

KIT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PAKETLER="cekirdek,tasarim,seo,youtube,video"
CLAUDE_DIZINLERI=""
CODEX="oto"
# Codex ~/.codex/skills ve ~/.agents/skills'i birlikte okur; ikisine kurmak her skill'i iki kez gösterir.
CODEX_DIZIN="$HOME/.codex/skills"
ANTIGRAVITY="oto"
# Antigravity'nin kullanıcı düzeyi kökü (builtin/skills/agy-customizations belgesi).
AG_KOK="$HOME/.gemini/config"
AG_EKLENTI="$AG_KOK/plugins/ajan-kiti"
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
  --antigravity / --antigravity-yok  Antigravity'ye kur / kurma (varsayılan: ~/.gemini/config ya da uygulama varsa)
  --kaldir                       Kitin oluşturduğu bağlantıları ve blokları kaldır
  --kontrol                      Yalnız skill dosyalarını doğrula, hiçbir şey kurma
  --bulut                        Bulut oturumu: skill+ajanları ~/.claude'a bağla, ilkeleri stdout'a yaz
EOF
}

while [ $# -gt 0 ]; do
  case "$1" in
    --paket|--claude|--codex-dizin)
      [ $# -ge 2 ] || { echo "$1 bir değer ister." >&2; kullanim >&2; exit 2; } ;;
  esac
  case "$1" in
    --paket) PAKETLER="$2"; shift 2 ;;
    --claude) CLAUDE_DIZINLERI="$2"; shift 2 ;;
    --codex) CODEX="evet"; shift ;;
    --codex-yok) CODEX="hayir"; shift ;;
    --codex-dizin) CODEX_DIZIN="$2"; shift 2 ;;
    --antigravity) ANTIGRAVITY="evet"; shift ;;
    --antigravity-yok) ANTIGRAVITY="hayir"; shift ;;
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
  # Açıklama uzunluğu (1–1024) ve frontmatter; PyYAML gerektirmez.
  if command -v python3 >/dev/null 2>&1; then
    (cd "$KIT" && python3 araclar/aciklama.py kontrol) || hata=1
  else
    echo "UYARI: python3 yok; açıklama uzunluğu denetlenmedi."
  fi
  [ "$hata" -eq 0 ] && echo "Kontrol: $(skill_dizinleri | wc -l | tr -d ' ') skill geçerli."
  return "$hata"
}

# Bağlantı bizim mi: bu kitin içine gidiyor, ya da kırık ve hedef yolu kitin düzeninde
# (mutlak …/skills/<kitteki paket>/<bağlantının adı> ya da …/agents/claude/<bağlantının adı>.md): kit taşındıysa
# ya da klasör adı değiştiyse eski bağlantılar böyle kalır. Başka bir kit kopyasına giden canlı bağlantı ve
# kullanıcının kendi kırık bağlantısı (takılı olmayan disk, göreli yol) bizim değildir.
bizim_mi() {
  local h ad p
  h="$(readlink "$1")"
  case "$h" in "$KIT"/*) return 0 ;; esac
  if [ -e "$1" ]; then return 1; fi
  case "$h" in /*) ;; *) return 1 ;; esac
  ad="$(basename "$1")"
  case "$h" in */agents/claude/"$ad") case "$ad" in *.md) return 0 ;; esac ;; esac
  for p in "$KIT"/skills/*/; do
    case "$h" in */skills/"$(basename "$p")"/"$ad") return 0 ;; esac
  done
  return 1
}

# Hedef yoksa ya da bizim bağlantımızsa bağlar ve 0 döner; kullanıcının kendi dosyasına dokunmaz, 1 döner.
bagla() {
  local kaynak="$1" hedef="$2"
  if [ -L "$hedef" ]; then
    if bizim_mi "$hedef"; then rm "$hedef"
    elif [ -e "$hedef" ]; then echo "  atlandı (başka bağlantı var): $hedef"; return 1
    else echo "  atlandı (kullanıcıya ait kırık bağlantı): $hedef"; return 1; fi
  elif [ -e "$hedef" ]; then
    echo "  atlandı (kullanıcıya ait dosya var): $hedef"; return 1
  fi
  ln -s "$kaynak" "$hedef"
}

BAGLANAN=0
ATLANAN=0
HATA=0
skilleri_bagla() {
  local dizin="$1" d
  while IFS= read -r d; do
    if bagla "$d" "$dizin/$(basename "$d")"; then BAGLANAN=$((BAGLANAN + 1)); else ATLANAN=$((ATLANAN + 1)); fi
  done < <(skill_dizinleri)
}

# Bizim kırık bağlantılarımızı siler: kitten çıkarılmış skill/ajanların ve taşınmış kitin bıraktıkları.
kirik_baglantilari_temizle() {
  local dizin="$1" h
  [ -d "$dizin" ] || return 0
  for h in "$dizin"/*; do
    [ -L "$h" ] && [ ! -e "$h" ] || continue
    if bizim_mi "$h"; then rm "$h"; echo "  kırık bağlantı silindi: $h"
    else echo "  atlandı (kullanıcıya ait kırık bağlantı): $h"; fi
  done
}

baglantilari_kaldir() {
  local dizin="$1" h
  [ -d "$dizin" ] || return 0
  for h in "$dizin"/*; do
    [ -L "$h" ] || continue
    if bizim_mi "$h"; then rm "$h"
    elif [ ! -e "$h" ]; then echo "  atlandı (kullanıcıya ait kırık bağlantı): $h"; fi
  done
}

# Dosyadaki eski bloğu siler; içerik verilirse yeni bloğu sona ekler. Bloğun dışına dokunmaz.
# İşaret satırları CRLF satır sonuyla da tanınır. Başlangıç işareti var, bitiş yoksa, blok kapanmadan ikinci
# başlangıç geliyorsa ya da dosya okunamıyorsa dosyaya dokunmaz, 1 döner.
blok_yaz() {
  local dosya="$1" icerik="${2:-}" gecici kod=0
  # Çağıran "|| HATA=1" ile çağırır (set -e burada işlemez): yazma hataları elle yakalanır.
  mkdir -p "$(dirname "$dosya")" && touch "$dosya" && gecici="$(mktemp)" || return 1
  # Bloğu çıkar ve sondaki boş satırları kırp (tekrar kurulumda boşluk birikmesin).
  if [ -r "$dosya" ]; then
    awk -v b="$BASLA" -v e="$BITIR" '{k=$0; sub(/\r$/,"",k)} k==b{if(s){ic=1; exit} s=1;next} k==e{s=0;next} s{next} {l[++n]=$0; bos[n]=(k=="")}
      END{if(ic) exit 4; if(s) exit 3; while(n>0 && bos[n]) n--; for(i=1;i<=n;i++) print l[i]}' "$dosya" > "$gecici" || kod=$?
  else
    kod=5
  fi
  if [ "$kod" -ne 0 ]; then
    rm "$gecici"
    case "$kod" in
      3) echo "HATA: $dosya içinde \"$BASLA\" var ama \"$BITIR\" satırı yok; bloğun bittiği yer bilinmiyor." >&2
         echo "  Dosyaya dokunulmadı. Bloğun son satırından sonra \"$BITIR\" satırını ekle (ya da eski bloğu elle sil), sonra yeniden çalıştır." >&2 ;;
      4) echo "HATA: $dosya içinde iki \"$BASLA\" satırı iç içe: ilk blok kapanmadan ikincisi başlıyor; aradaki satırların kime ait olduğu bilinmiyor." >&2
         echo "  Dosyaya dokunulmadı. Kendi satırlarını bloğun dışına taşı, fazladan başlangıç satırını sil, sonra yeniden çalıştır." >&2 ;;
      *) echo "HATA: $dosya okunamadı (izinlerini denetle). Dosyaya dokunulmadı." >&2 ;;
    esac
    return 1
  fi
  if [ -n "$icerik" ]; then
    {
      [ -s "$gecici" ] && echo
      echo "$BASLA"
      echo "<!-- Bu blok ajan-kiti/kur tarafından yönetilir; elle değişiklik sonraki kurulumda silinir. Kaynak: $KIT/global/DISIPLIN.md + AGENTS.md -->"
      echo "$icerik"
      echo "$BITIR"
    } >> "$gecici"
  fi
  cat "$gecici" > "$dosya" || { rm -f "$gecici"; echo "HATA: $dosya yazılamadı." >&2; return 1; }
  rm "$gecici"
  [ -s "$dosya" ] || rm "$dosya"
}

claude_kur() {
  local c="$1" d a
  mkdir -p "$c/skills" "$c/agents"
  kirik_baglantilari_temizle "$c/skills"
  kirik_baglantilari_temizle "$c/agents"
  skilleri_bagla "$c/skills"
  for a in "$KIT"/agents/claude/*.md; do bagla "$a" "$c/agents/$(basename "$a")" || true; done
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

antigravity_var_mi() {
  case "$ANTIGRAVITY" in evet) return 0 ;; hayir) return 1 ;; esac
  [ -d "$AG_KOK" ] || [ -d /Applications/Antigravity.app ]
}

# Antigravity eklentisi tamamen bu kitten üretilir; işaret dosyası yoksa (kullanıcının kendi klasörü) dokunmaz.
antigravity_eklenti_sil() {
  [ -d "$AG_EKLENTI" ] || return 0
  if [ -f "$AG_EKLENTI/.ajan-kiti" ]; then rm -rf "$AG_EKLENTI"
  else echo "  atlandı (kitin üretmediği klasör): $AG_EKLENTI" >&2; return 1; fi
}

antigravity_kur() {
  local d
  mkdir -p "$AG_KOK/skills" "$AG_KOK/plugins"
  kirik_baglantilari_temizle "$AG_KOK/skills"
  skilleri_bagla "$AG_KOK/skills"
  antigravity_eklenti_sil || return 0
  mkdir -p "$AG_EKLENTI/rules" "$AG_EKLENTI/agents"
  touch "$AG_EKLENTI/.ajan-kiti"
  cat > "$AG_EKLENTI/plugin.json" <<'JSON'
{
  "name": "ajan-kiti",
  "displayName": "ajan-kiti",
  "version": "1.0.0",
  "description": "Claude ve Codex ile ortak çalışma disiplini, uzman alt ajanlar ve codebase-memory-mcp (ajan-kiti/kur.sh üretir)."
}
JSON
  # Kural: aynı ortak ilkeler + Antigravity'ye özgü kısa not. Sınır dosya başına 24 KB.
  {
    printf -- '---\ntrigger: always_on\n---\n\n'
    echo "<!-- ajan-kiti/kur.sh üretir; elle değişiklik sonraki kurulumda silinir. Kaynak: $KIT/global/ -->"
    cat <<'NOT'
> **Antigravity notu.** Aşağıdaki ilkeler Claude ve Codex ile ortaktır ve burada da aynen geçerlidir.
> Metinde `CLAUDE.md` geçen yerde projenin `GEMINI.md` / `AGENTS.md` dosyasını oku. Skill'ler
> `~/.gemini/config/skills` altında, açıklamalarına göre etkinleşir; uzman roller (`inceleyici`, `kuskucu`,
> `guvenlik-denetcisi` …) bu eklentide alt ajandır. Claude araç adlarının karşılığı: Bash → `run_command`,
> Read/Grep/Glob → `read_file`, Edit → `edit_file`, Write → `write_file`, WebSearch/WebFetch → `search_web`.

NOT
    cat "$KIT/global/DISIPLIN.md"; echo; cat "$KIT/global/AGENTS.md"
  } > "$AG_EKLENTI/rules/AGENTS.md"
  if [ "$(wc -c < "$AG_EKLENTI/rules/AGENTS.md")" -gt 24000 ]; then
    echo "  UYARI: rules/AGENTS.md 24 KB'yi aşıyor; Antigravity sonunu kırpar." >&2
  fi
  # Claude alt ajanları → Antigravity alt ajanı (migrate-agent-settings eşlemesi).
  if command -v python3 >/dev/null 2>&1; then
    python3 - "$KIT/agents/claude" "$AG_EKLENTI/agents" <<'PY2'
import sys, pathlib
src, dst = map(pathlib.Path, sys.argv[1:])
ESLEME = {"Read": ["read_file"], "Grep": ["read_file"], "Glob": ["read_file"], "Edit": ["edit_file"],
          "MultiEdit": ["edit_file"], "Write": ["write_file"], "Bash": ["run_command", "manage_task"],
          "WebSearch": ["search_web"], "WebFetch": ["search_web"]}
HEPSI = ["read_file", "edit_file", "write_file", "run_command", "manage_task", "search_web"]
for f in sorted(src.glob("*.md")):
    _, fm, govde = f.read_text(encoding="utf-8").split("---", 2)
    alan = dict(l.split(":", 1) for l in fm.strip().splitlines() if ":" in l)
    alan = {k.strip(): v.strip() for k, v in alan.items()}
    araclar = []
    for t in (alan["tools"].split(",") if alan.get("tools") else []):
        for a in ESLEME.get(t.strip(), []):
            if a not in araclar: araclar.append(a)
    araclar = araclar or HEPSI
    ad = alan.get("name", f.stem)
    (dst / f.name).write_text(
        f"---\nname: {ad}\ndescription: {alan['description']}\nsubagent: true\nmainAgent: false\n"
        f"tools: [{', '.join(araclar)}]\n---\n{govde}", encoding="utf-8")
PY2
  else
    echo "  python3 yok: alt ajanlar Antigravity'ye aktarılmadı." >&2
  fi
  # Yerel MCP: yalnız codebase-memory-mcp (anahtar istemez). Anahtarlı/OAuth sunucular bilerek aktarılmaz.
  if [ -x "$HOME/.local/bin/codebase-memory-mcp" ]; then
    printf '{\n  "mcpServers": {\n    "codebase-memory-mcp": { "command": "%s", "args": [] }\n  }\n}\n' \
      "$HOME/.local/bin/codebase-memory-mcp" > "$AG_EKLENTI/mcp_config.json"
  fi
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
    if [ -f "$c/CLAUDE.md" ]; then blok_yaz "$c/CLAUDE.md" || HATA=1; fi
    echo "Claude: kaldırıldı → $c"
  else
    claude_kur "$c"
    blok_yaz "$c/CLAUDE.md" "$ILKELER" || HATA=1
    echo "Claude: kuruldu → $c"
  fi
done < <(claude_dizinleri)

if codex_var_mi; then
  if [ "$MOD" = "kaldir" ]; then
    baglantilari_kaldir "$CODEX_DIZIN"
    if [ -f "$HOME/.codex/AGENTS.md" ]; then blok_yaz "$HOME/.codex/AGENTS.md" || HATA=1; fi
    echo "Codex: kaldırıldı"
  else
    mkdir -p "$CODEX_DIZIN"
    kirik_baglantilari_temizle "$CODEX_DIZIN"
    skilleri_bagla "$CODEX_DIZIN"
    blok_yaz "$HOME/.codex/AGENTS.md" "$ILKELER" || HATA=1
    echo "Codex: kuruldu → $CODEX_DIZIN, ~/.codex/AGENTS.md"
  fi
else
  echo "Codex bulunamadı; atlandı (zorlamak için --codex)."
fi

if antigravity_var_mi; then
  if [ "$MOD" = "kaldir" ]; then
    baglantilari_kaldir "$AG_KOK/skills"
    antigravity_eklenti_sil || true
    echo "Antigravity: kaldırıldı"
  else
    antigravity_kur
    echo "Antigravity: kuruldu → $AG_KOK/skills, $AG_EKLENTI"
  fi
else
  echo "Antigravity bulunamadı; atlandı (zorlamak için --antigravity)."
fi

if [ "$ATLANAN" -gt 0 ]; then
  echo "UYARI: $ATLANAN skill bağlantısı atlandı (yerinde kullanıcıya ait dosya ya da başka yere giden bağlantı var; yukarıdaki 'atlandı' satırları)." >&2
  if [ "$BAGLANAN" -eq 0 ]; then echo "HATA: hiçbir skill bağlanamadı." >&2; HATA=1; fi
fi
if [ "$HATA" -ne 0 ]; then
  echo "Tamamlanmadı: yukarıdaki HATA satırlarını gider, sonra yeniden çalıştır." >&2
  exit 1
fi
if [ "$MOD" = "kur" ]; then
  echo "Bitti. Açık oturumları yeniden başlat. Güncelleme: git pull && bash \"$KIT/kur.sh\""
fi
