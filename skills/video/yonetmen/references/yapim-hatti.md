# Yapım hattı ve film panosu (Referans)

> `yapim-amiri` her işte, yönetmen altı sahneden uzun işte okur. Tek sahnelik işte pano açılmaz, `durum.md` yeter.
> Kaynak: AI Animation Studio Pack (20.12.2026), kitin kapılarına uyarlandı. Projenin onay kuralları önce gelir.

## 1. Hat türü ve sürükleyen

| Tür | Ne zaman | Çalışan aşamalar |
|---|---|---|
| A. Öykülü bölüm | karakterler, birkaç sahne, 1 dk+ | hepsi |
| B. Tek plan gösteri | ≤30 sn, tek kamera yolu | fikir, varlık, prova, üretim, kurgu |
| C. Karakter parçası | ≤30 sn, tek karakter (Shorts) | fikir, karakter seti, plan listesi, üretim, kurgu |
| D. Anlatılı belgesel | anlatım taşıyor, çok mekân | **önce metin ve kaynak**, görünüş, varlık, üretim, sese kurgu |
| E. Ritimli klip | müzik taşıyor | **önce anlam tablosu, parça ve ritim ızgarası**, klibin tezi, plan blokları, üretim, parçaya kurgu; sınavı `film-sinavlari.md` §2 |

**Sürükleyen** tek seçilir: resim (eylem, sessiz komedi) · söz (muhabbet, anlatım) · müzik. Sürükleyen önce kilitlenir, öbürleri ona uyar.

## 2. Aşamalar ve bitti ölçütü

| Aşama | Yapan | Denetleyen | Bitti |
|---|---|---|---|
| Hat planı | yapim-amiri | kullanıcı | `hat-plani.md` dolu, iki deneme planı seçili |
| Yeşil ışık | yapimci | kullanıcı | puan ≥10/12, başlık ve kapak vaadi yazılı |
| Fikir, defter | yonetmen | kullanıcı | defter §1 onaylı |
| Metin | senarist | olgu-denetcisi (gerçek olayda), izleyici, yonetmen, sonra kullanıcı | kullanıcı onayı (komedide "güldüm") |
| Plan listesi | goruntu + oyunculuk + ses | yonetmen | her planın eylem sırası, kamerası, süresi, yolu var |
| Görünüş ve varlıklar | istem-yazari ya da motor | sanat-yonetmeni | varlık `onaylı` |
| Prova | goruntu-yonetmeni | yonetmen (öykü), istem-yazari (kullanılabilir mi) | kim kimdir açıklamasız okunuyor |
| Üretim | canlandirici (motor) ya da istem-yazari (model) | kurgucu (komşu planlarla) | planın en az bir işe yarar çekimi var |
| Kurgu ve miks | kurgucu + ses-yonetmeni | izleyici, yonetmen, taze göz | son denetim temiz, kullanıcı izledi |

**Yapan onaylamaz.** Varlıklar planlar kesinleşirken hazırlanır; kurgu ilk çekimle başlar, sona bırakılmaz.

## 3. Geçit vermeyen kapılar
1. Varlığı onaysız plan üretime girmez.
2. Prova gerektiren plan yalnız yazıyla üretilmez ([`uretken-cizim-video.md`](uretken-cizim-video.md) §3).
3. Deneme sınırı dolan plan yol değiştirmeden sürmez. Sıra: provaya gönder → böl ya da birleştir → eylemi sadeleştir → fikri kes.
4. Plan, kurguda iki komşusunun arasında görülmeden bitmiş sayılmaz.
5. Kredi ya da dış hesap: kullanıcının açık "evet"i.

## 4. Bütçe
- Varsayılan deneme sınırı **3 üretim** (SKILL.md), sahne denetimi 2 tur. Paketin 10–20 denemelik sınırı alınmadı.
- Başlangıç payı (paketin önerisi, ölçülmedi): varlık %15 · deneme %10 · planlar %65 · yedek %10.
- **Uyarı ölçüsü** (paketin beyanı, doğrulanmadı): tamamı video modeliyle 5 dakikalık aksiyon komedisi 9 kişi, 3–4 hafta, ≈15.000 üretim, ≈30.000 dolar. Uzun işte projenin motoru (varsa) ve hazır varlık bu yüzden önce gelir.
- Kullanıcının vakti de bütçedir: onay bekleyen işler tek seferde, birlikte sunulur.

## 5. Pano
Video klasöründe `pano/`. Var olan dosyaların yerine geçmez: `durum.md` (hedef, kilitler, son karar), `yonetmen-defteri.md`, `senaryo.md`, `plan-listesi.md` tek kaynak olarak kalır.

| Dosya | Yazan | İçinde |
|---|---|---|
| `hat-plani.md` | yapim-amiri | tür, aşamalar, araç, bütçe, risk |
| `tablo.md` | her rol kendi sütununu | plan başına tek satır; son sütun engel |
| `varliklar.md` | sanat-yonetmeni | varlık listesi ve onay |
| `istemler.md` | istem-yazari | her istem, deneme no, ne değişti |
| `cekimler.md` | kurgucu | çekim kararı, işe yarayan saniyeler |
| `mesajlar.md` | hepsi, yalnız araçla | roller arası istek ve ret |

```bash
P=~/.claude/skills/yonetmen/references/pano.py     # Codex: ~/.codex/skills/…
python3 $P ac <video klasörü>
python3 $P oku <video klasörü> kurgucu             # işe başlarken: bana gelenler, takılan planlar, onaysız varlıklar
python3 $P mesaj <video klasörü> kurgucu istem-yazari P12 "Tut: ilk 2 sn. Sorun: el bardaktan kopuyor. Gereken: temas sürsün."
python3 $P bitti <video klasörü> 3
```
- Başlarken oku, başkasının kararını tahmin etme. Bitirirken kendi dosyanı yaz, mesajını bırak, tabloda kendi sütununu güncelle.
- Yalnız kendi dosyana yaz; başkasınınki değişecekse mesaj at. Yazmadan hemen önce dosyayı yeniden oku.
- Mesaj tek istek taşır: neye dokunulmayacak · sorun · gereken.

## 6. Stüdyo odası
Kullanıcı "stüdyo" derse ya da altı sahneden uzun iş isterse ana oturum yönetmen olur ve odayı yürütür: `pano oku` → sıradaki rolü çağır →
çıktısını denetle → panoya işle. Roller birbirine pano mesajıyla itiraz eder; düzeltmeyi işin sahibi yapar, kararı yönetmen verir.
Aynı anda en çok 3 alt ajan. Oda kullanıcı için yalnız üç şeyde durur: onay, kredi, gülüp gülmediği. Durunca ne yapacağını tek cümleyle söyler.

## 7. Kullanıcı notunu okumak
- "Yapay", "düz", "bayağı", "sinematik değil": sözcük değil **üslup** tutmamıştır; istemi parlatma, görünüşü yeniden kur.
- Kısa ve sert ret: savunma yapma, soru yağdırma; nedeni bir cümleyle söyle ve yeniden kur (tur sınırı geçerli).
- "Daha iyi ama", "neredeyse": yön doğru, yalnız söylenen şeyi değiştir. "Daha iyi yap" hiçbir zaman "kısalt" demek değildir.
