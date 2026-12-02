#!/usr/bin/env bash
# Bir kerelik geçiş (macOS/Linux): ~/Claude/agent-platform ve önceki ajan-kiti kurulum kalıntılarını
# tek kite toplar. Varsayılan yalnız PLAN gösterir; --uygula ile çalışır. Hiçbir şey silinmez:
# değişen ya da kaldırılan her gerçek dosya tarihli arşiv klasörüne taşınır.
#   bash gecis.sh                          # plan
#   bash gecis.sh --uygula                 # uygula, ardından kur.sh'i çalıştır
#   bash gecis.sh --uygula --eskileri-arsivle   # ek olarak grilling/handoff/diagnosing-bugs'ı arşivle
set -euo pipefail

KIT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PLATFORM="$HOME/Claude/agent-platform"
ARSIV="$HOME/Claude/_arsiv/$(date +%Y-%m-%d)/ajan-kiti-gecis-$(date +%H%M%S)"
UYGULA=0
ESKILER=0
# Kitteki sorgula/devir/hata-ayiklama bu yerel skill'lerin Türkçe sentezidir.
ESKI_SKILLER="grilling handoff diagnosing-bugs"
SKILL_DIZINLERI="$HOME/.claude/skills $HOME/.codex/skills $HOME/.agents/skills"
PROFILLER="$HOME/.claude-ikinci $HOME/.claude-ucuncu $HOME/.claude-server-commander"

while [ $# -gt 0 ]; do
  case "$1" in
    --uygula) UYGULA=1 ;;
    --eskileri-arsivle) ESKILER=1 ;;
    *) echo "Bilinmeyen seçenek: $1" >&2; exit 2 ;;
  esac
  shift
done

islem=0
yap() { # açıklama, komut...
  islem=$((islem + 1)); echo "- $1"; shift
  if [ "$UYGULA" -eq 1 ]; then "$@"; fi
}
arsivle() { # yol → arşive taşı (göreli yapı korunur)
  local hedef="$ARSIV${1#$HOME}"
  mkdir -p "$(dirname "$hedef")" && mv "$1" "$hedef"
}
yedekle() { local hedef="$ARSIV${1#$HOME}"; mkdir -p "$(dirname "$hedef")" && cp -p "$1" "$hedef"; }
blok_sil() { # dosya, başlangıç, bitiş
  local g; g="$(mktemp)"
  awk -v b="$2" -v e="$3" '$0==b{s=1;next} $0==e{s=0;next} s{next} {l[++n]=$0}
    END{while(n>0 && l[n]=="") n--; for(i=1;i<=n;i++) print l[i]}' "$1" > "$g"
  cat "$g" > "$1"; rm "$g"
}

echo "ajan-kiti geçişi — $([ "$UYGULA" -eq 1 ] && echo UYGULANIYOR || echo PLAN, değişiklik yok)"
echo "Arşiv: $ARSIV"
echo

echo "1) agent-platform bağlantıları ve talimat blokları"
for d in $SKILL_DIZINLERI; do
  [ -d "$d" ] || continue
  for h in "$d"/*; do
    [ -L "$h" ] || continue
    case "$(readlink "$h")" in "$PLATFORM"/*) yap "bağlantıyı kaldır: $h" rm "$h" ;; esac
  done
done
for f in "$HOME/.claude/CLAUDE.md" "$HOME/.codex/AGENTS.md"; do
  if [ -f "$f" ] && grep -qx '<!-- agent-platform:start -->' "$f"; then
    yap "yedekle ve agent-platform bloğunu çıkar: $f" yedekle "$f"
    if [ "$UYGULA" -eq 1 ]; then blok_sil "$f" '<!-- agent-platform:start -->' '<!-- agent-platform:end -->'; fi
  fi
done
if [ -d "$PLATFORM" ]; then
  yap "klasörü arşive taşı (içeriği kitte, kayıtları kayit/agent-platform/): $PLATFORM" arsivle "$PLATFORM"
fi

echo; echo "2) Hesap olmayan klasörlerdeki önceki kurulum kalıntıları"
for p in $PROFILLER; do
  [ -d "$p" ] || continue
  for alt in skills agents; do
    [ -d "$p/$alt" ] || continue
    for h in "$p/$alt"/*; do
      [ -L "$h" ] || continue
      case "$(readlink "$h")" in */ajan-kiti/*) yap "bağlantıyı kaldır: $h" rm "$h" ;; esac
    done
  done
  if [ -f "$p/CLAUDE.md" ] && grep -qx '<!-- ajan-kiti:basla -->' "$p/CLAUDE.md"; then
    yap "yedekle ve ajan-kiti bloğunu çıkar: $p/CLAUDE.md" yedekle "$p/CLAUDE.md"
    if [ "$UYGULA" -eq 1 ]; then
      blok_sil "$p/CLAUDE.md" '<!-- ajan-kiti:basla -->' '<!-- ajan-kiti:bitir -->'
      [ -s "$p/CLAUDE.md" ] || rm "$p/CLAUDE.md"
    fi
  fi
  if [ "$UYGULA" -eq 1 ]; then rmdir "$p/skills" "$p/agents" 2>/dev/null || true; fi
done

echo; echo "3) Uzman ajanlar kitin tek kaynağına bağlanır (yalnız içerik birebir aynıysa)"
for a in "$KIT"/agents/claude/*.md; do
  h="$HOME/.claude/agents/$(basename "$a")"
  if [ -f "$h" ] && [ ! -L "$h" ]; then
    if cmp -s "$a" "$h"; then
      yap "aynı içerik, arşivle → kur.sh bağlayacak: $h" arsivle "$h"
    else
      echo "- ATLANDI (içerik kitten farklı; elle karşılaştırın): $h"
    fi
  fi
done

echo; echo "4) Kitteki karşılığı olan eski yerel skill'ler: $ESKI_SKILLER"
for s in $ESKI_SKILLER; do
  g="$HOME/.claude/skills/$s"
  if [ ! -d "$g" ] || [ -L "$g" ]; then continue; fi
  if [ "$ESKILER" -eq 1 ]; then
    yap "arşive taşı: $g" arsivle "$g"
    for d in $SKILL_DIZINLERI; do
      if [ -L "$d/$s" ] && [ "$(readlink "$d/$s")" = "$g" ]; then yap "ona giden bağlantıyı kaldır: $d/$s" rm "$d/$s"; fi
    done
  else
    echo "- bırakıldı (arşivlemek için --eskileri-arsivle): $g"
  fi
done

echo
if [ "$UYGULA" -eq 1 ]; then
  echo "Geçiş tamam ($islem işlem). Kit kuruluyor:"; echo
  bash "$KIT/kur.sh"
else
  echo "Plan: $islem işlem. Uygulamak için: bash \"$KIT/gecis.sh\" --uygula"
fi
