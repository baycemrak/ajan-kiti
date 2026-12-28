---
name: huashu-motion
description: Ürün, marka, kampanya ve uygulama tanıtım filmini kodla (HTML + GSAP, 3B nesne dahil) hızlı üretir; müzik ve efekti filmle birlikte kurar, tarayıcıdaki stüdyoda kareye tıklanıp not bırakılır. "Huashu", "huashu-motion", "lansman filmi", "kampanya videosu", "hızlı ürün reklamı", "logo ve yazı animasyonlu tanıtım" dendiğinde kullan. Fotogerçekçi ürün ve gerçek kumaş, ışık için blender-3d; ekran kaydı ve harita film-atolyesi; öykülü film yonetmen.
---

# Huashu Motion (yönlendirici)

- **Araç:** `~/.config/ajan-kiti/dis-depolar/huashu-motion` (alchaincyf/huashu-motion 0.6.1, commit eae3d7f, MIT). Yoksa: `python3 araclar/dis_araclar.py --kur huashu-motion` (kit kökünde).
- **Komut:** `OM=~/.config/ajan-kiti/dis-depolar/huashu-motion/skills/huashu-motion/bin/om` → `$OM new|check|still|sound|render|qa|studio …`. Node 22+, ffmpeg ve kurulu Chrome yeter; `npm install` yok.
- **Rehber:** işe başlarken klondaki `skills/huashu-motion/SKILL.md`'yi oku ve akışını izle (gerçek malzeme → üç yön → kullanıcı seçer → plan → film → denetim). Aşağıdakiler onun önüne geçer.

## Önce bunlar geçerli

1. **Projenin kuralları kazanır:** onaylı ürün bilgisi, logo, yazı tipi, renk ve ses. Ürün hakkında yalnız kullanıcının ya da ürün kaynağının söylediği yazılır; fiyat, ölçü, garanti uydurulmaz.
2. **Var olan ürün filmi hattını değiştirme.** Projede onaylı 3B model ya da film varsa buradaki kaba 3B nesne onun yerine geçmez; o filmden alınan plan ya da görsel malzeme olur, yazı, tempo ve kampanya katmanı burada yapılır.
3. **İmza kapalı:** kendi markamızın filminde kökte `data-om-signature="off"` (rehber sipariş edilmiş işte buna izin veriyor).
4. **İnternetten indiren komutlar** (`om samples build`, `om music build`, `om voice`) önce kullanıcıya boyutuyla söylenir. Son ses projenin onaylı ses yoluyla yapılır, `om sound --music <dosya>` ile bağlanır.
5. **Rehberdeki "sürüm denetimi" bölümünü atla:** sürüm sabittir. Paylaşım metni (`om share`) yalnız istenirse; hiçbir yere yükleme yapılmaz.
6. `npx skills add` ve `npx huashu-motion` kullanma; klondaki sabit sürüm çalışır.
7. "豆子花叔" karakteri yazarın kendi çizimidir, MIT dışındadır: `storytime` şablonundaki figür filme girmez.

## Teslim

`om check` 0 hata → `om render` → `om qa <proje> --sheet` ve kare panosu gözle → projenin kalite denetimi. Dikey film için ölçü baştan `data-width="1080" data-height="1920"` kurulur; yatay film sonradan kırpılmaz.
Ajan duyamaz: müzik seçimi ve seviye kullanıcının kulağına gider.
