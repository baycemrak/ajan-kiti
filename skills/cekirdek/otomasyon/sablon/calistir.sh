#!/bin/bash
# calistir.sh — zamanlanmış işi saran en küçük iskelet: durdurma düğmesi, tek örnek, zaman aşımı,
# yapılandırılmış log, nabız, başarısızlıkta bildirim, varsayılan kuru çalıştırma.
#
#   calistir.sh [--gercek] -- /mutlak/yol/komut [argüman...]
#
# İş KURU_CALISTIRMA değişkenini okur: 1 ise dışa yazmaz, yalnız ne yapacağını yazar (varsayılan);
# 0 yalnız --gercek ile gelir. Çıkış: işin kendi kodu · 124 zaman aşımı · 0 atlandı · 64 kullanım hatası.
# Ayar (ortam): OTOMASYON_AD · OTOMASYON_DURUM (durum klasörü) · OTOMASYON_ZAMAN_ASIMI (tam sayı sn, > 0) ·
#               OTOMASYON_BILDIR (mutlak yollu komut; tek argüman olarak iletiyi alır)
# Durdurma düğmesi: durum klasörüne DUR adlı dosya koy; silince iş yeniden çalışır.
set -euo pipefail
export PATH="/usr/local/bin:/opt/homebrew/bin:/usr/bin:/bin"  # cron/launchd PATH'i dardır; işin göreceği PATH burada sabit

AD="${OTOMASYON_AD:-ornek-is}"
DURUM="${OTOMASYON_DURUM:-$HOME/.local/state/otomasyon/$AD}"
ZAMAN_ASIMI="${OTOMASYON_ZAMAN_ASIMI:-900}"
BILDIR="${OTOMASYON_BILDIR:-}"

KURU=1
if [ "${1:-}" = "--gercek" ]; then KURU=0; shift; fi
if [ "${1:-}" != "--" ] || [ "$#" -lt 2 ]; then
  echo "kullanım: calistir.sh [--gercek] -- /mutlak/yol/komut [argüman...]" >&2; exit 64
fi
shift
case "$1" in /*) ;; *) echo "komut mutlak yol olmalı: $1" >&2; exit 64 ;; esac
# Sayı olmayan süre bekçinin sleep'ini düşürür, zaman aşımı sessizce kapanır.
case "$ZAMAN_ASIMI" in
  *[!0-9]* | 0) echo "OTOMASYON_ZAMAN_ASIMI sıfırdan büyük tam sayı (sn) olmalı: $ZAMAN_ASIMI" >&2; exit 64 ;;
esac

mkdir -p "$DURUM"
LOG="$DURUM/calisma.log"  # shortcut: log döndürülmez, günde birkaç çalışmaya göre; sık çalışan işte newsyslog/logrotate ekle
kayit() { printf 'ts=%s ad=%s kuru=%s %s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$AD" "$KURU" "$*" >>"$LOG"; }

if [ -e "$DURUM/DUR" ]; then kayit "olay=atlandi neden=dur"; exit 0; fi

# Tek örnek: mkdir atomiktir. Kilidi tutan süreç ölmüşse kilit devralınır.
# shortcut: pid dosyası yazılmadan önceki anlık pencerede ve pid yeniden kullanımında yanılabilir;
# dakikada birden sık çalışan ya da paralel başlatılan işte flock (Linux) / lockf (macOS) kullan.
KILIT="$DURUM/kilit"
if ! mkdir "$KILIT" 2>/dev/null; then
  ESKI=""
  if [ -r "$KILIT/pid" ]; then ESKI="$(cat "$KILIT/pid")"; fi
  if [ -n "$ESKI" ] && kill -0 "$ESKI" 2>/dev/null; then
    kayit "olay=atlandi neden=kilit pid=$ESKI"; exit 0
  fi
  kayit "olay=olu_kilit pid=${ESKI:-yok}"
  rm -rf "$KILIT"
  mkdir "$KILIT"
fi
echo "$$" >"$KILIT/pid"

IS=""
BEKCI=""
temizle() {
  if [ -n "$BEKCI" ]; then
    pkill -P "$BEKCI" 2>/dev/null || true  # denetim-yoksay: bekçinin sleep'i çoktan bitmiş olabilir
    kill "$BEKCI" 2>/dev/null || true      # denetim-yoksay: bekçi çoktan bitmiş olabilir
  fi
  if [ -n "$IS" ]; then
    kill -TERM "$IS" 2>/dev/null || true   # denetim-yoksay: iş normal bittiyse süreç yoktur
  fi
  rm -rf "$KILIT"
}
trap temizle EXIT
trap 'kayit "olay=kesildi"; exit 143' TERM INT

kayit "olay=basla komut=$1 sinir=${ZAMAN_ASIMI}s"
BASLANGIC="$(date +%s)"
rm -f "$DURUM/zaman-asimi"
KURU_CALISTIRMA="$KURU" "$@" >>"$LOG" 2>&1 </dev/null &
IS=$!
# Zaman aşımı bekçisi: önce TERM, 10 sn sonra KILL.
# shortcut: sinyal yalnız doğrudan çocuğa gider; iş alt süreç başlatıyorsa TERM'i onlara kendisi iletmeli.
( sleep "$ZAMAN_ASIMI"; : >"$DURUM/zaman-asimi"; kill -TERM "$IS"; sleep 10; kill -KILL "$IS" ) </dev/null >/dev/null 2>&1 &
BEKCI=$!
KOD=0
wait "$IS" || KOD=$?
IS=""
SURE=$(( $(date +%s) - BASLANGIC ))

if [ -e "$DURUM/zaman-asimi" ]; then
  rm -f "$DURUM/zaman-asimi"
  KOD=124
  kayit "olay=zaman_asimi sure=${SURE}s"
elif [ "$KOD" -eq 0 ]; then
  kayit "olay=bitti kod=0 sure=${SURE}s"
  # Nabız: yalnız gerçek ve başarılı çalışma son-basari'yi yeniler; onu izleyen ayrı bir denetim olmalı.
  if [ "$KURU" -eq 0 ]; then date -u +%Y-%m-%dT%H:%M:%SZ >"$DURUM/son-basari"; else date -u +%Y-%m-%dT%H:%M:%SZ >"$DURUM/son-kuru"; fi
else
  kayit "olay=hata kod=$KOD sure=${SURE}s"
fi

if [ "$KOD" -ne 0 ] && [ -n "$BILDIR" ]; then
  if ! "$BILDIR" "$AD başarısız: kod=$KOD, log: $LOG" >>"$LOG" 2>&1; then kayit "olay=bildirim_gitmedi"; fi
fi
exit "$KOD"
