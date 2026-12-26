---
name: muzik
description: Şarkı yazımı ve üretimi - Türkçe şarkı sözü (hece, durak, vurgu, kafiye, söylenebilirlik), müzik modeli için stil ve söz istemi (Suno ve benzerleri), gelen kaydın ölçümle denetimi, master hedefleri ve şarkı başına lisans kaydı. "şarkı yaz", "söz yaz", "şarkı sözü", "Suno istemi", "stil istemi", "şarkıyı üret", "kaydı denetle", "master", "albüm planı", "cover yap" dendiğinde kullan. Filme efekt ve ortam sesi earshot / real-sound; klipte ses-görüntü senkronu yonetmen. Write Turkish song lyrics, music-model prompts, and check takes by measurement.
---

# Müzik

Ajan duyamaz. Bu skill sözü ölçer, istemi kurar, kaydı sayıyla eler; **güzelliğine kullanıcının kulağı karar verir.**
Projenin kuralları önce gelir: tarz yönü, telif (kimin sözü ve bestesi kullanılabilir), kredi onayı, yasak adlar, beyan. İşe başlamadan oku.
Esin kaynağı sanatçı, şarkı ve grup adı isteme de dosyaya da yazılmaz; ses, çalgı ve dönem tarif edilir.

## 1. Şarkının fikri (sözden önce)

| Satır | Yaz | Geçme şartı |
|---|---|---|
| Mesele | Şarkı kimin ağzından, kime, ne söylüyor | Tek cümle; "aşk acısı" değil, belli bir an |
| Kanca | Nakaratın akılda kalacak satırı | 4–8 hece, konuşurken de söylenir, şarkının adı olabilir |
| Resim | Şarkıdan akılda kalacak tek görüntü | Somut nesne ya da yer; soyut söz değil |
| Dönüş | Son nakarat ilkinden neyle farklı | Aynı söz yeni anlam taşır ya da tek kelime değişir |

Üç ayrı mesele yaz, kullanıcı seçer. Var olan sözde (şiir, türkü, eski şarkı) geçerli sürümü önce kullanıcıya göster; tek kelime değiştirmeden önce sor.

## 2. Türkçe söz

- **Hece.** Türkçede hece sayısı ünlü sayısıdır. Aynı bölümün satırları aynı ya da düzenli değişen sayıda olur (8-8-8-8, 7-5-7-5, 11'li). Düzensiz satır ezgiye sığmaz, model heceyi yutar ya da uzatır.
- **Durak.** Uzun satır nefes yerinden bölünür (4+4, 4+3, 6+5). Durak kelimeyi ortasından kesmez.
- **Vurgu.** Vurgu çoğu kelimede son hecededir; yer adlarında ve zarfların çoğunda başa yakındır, olumsuzluk eki (-me/-ma) ve soru eki (mi) vurguyu kendinden önceki heceye bırakır. Kancanın en önemli kelimesini güçlü vuruşa, vurgulu hecesiyle koy; vurgusuz eki uzun notaya düşürme.
- **Uzun nota açık ünlü ister.** Satır sonu ve uzayan heceler a, e, o ile ya da ünlüyle biten heceyle rahat söylenir; kapalı ve sert hece (-rk, -st, -çt) kısa notada kalır.
- **Ulama ve yığın.** Ünsüzle biten kelime ünlüyle başlayana bağlanır, akar. Üç ünsüz yan yana gelirse (dört strateji) dil takılır; hızlı tempoda böl.
- **Kafiye.** Kafiye anlamı taşıyan kelimede olmalı; yalnız ek benzerliği (-ıyorum / -ıyorum) redif olur, tek başına yavan kalır. Şema bölümden bölüme tutarlı olur. Kafiye için cümle bükülmez: konuşurken kurulmayan cümle şarkıda da sırıtır.
- **Somut yaz.** Her dörtlükte en az bir görülen, dokunulan, duyulan şey. "Yüreğim yanıyor", "gözyaşım sel oldu" gibi ilk akla gelen sözler elenir; yerine o insanın o gün gördüğü şey.
- **Nakarat** kıtadan kısa, sade ve tekrarlı olur; kıta anlatır, nakarat söyler. Köprü yeni bilgi ya da ters bakış getirir, kıtanın tekrarı değildir.

Ölç:
```
python3 betik/hece.py sozler.txt
```
Satır başına hece, bölümün olağan ölçüsü, kafiye şeması, ölçüden sapan satır, rakam ve ünsüz yığını uyarısı verir. Vurguyu ve ezgiye oturmayı ölçmez: sözü yüksek sesle, tempoyla oku; takıldığın yer modelin de takılacağı yerdir.
Söz kullanıcı onayından geçmeden üretim başlamaz.

## 3. Üretim istemi

Modelin güncel sürümünü, alan sınırlarını ve kredi bedelini bağlı araçtan oku (Suno MCP'de model ve ayar listesi); bu dosyadaki hiçbir sınır ezbere kullanılmaz. Harcamadan önce tahmini krediyi söyle.

**Stil alanı** (düzyazı değil, virgüllü tarif; önemli olan başta):
`tür ve dönem hissi · tempo (bpm ya da "ağır", "aksak 9/8") · ritim çalgısı ve nasıl çalındığı · taşıyıcı çalgılar · vokal (cinsiyet, ton, yakınlık, dil) · kayıt dokusu (canlı oda, bant, kuru, geniş) · duygu`
- Çalgıyı işiyle yaz: "tokmakla çalınan hipnotik tomlar", "yankılı tek gitar ezgisi". İstenmeyeni hariç tutma alanına yaz (ör. synth, elektronik davul).
- Aynı istemde birbirini iten iki yön verme (hem "minimal" hem "epik orkestra").
- Dil ve telaffuz: Türkçe sözde vokalin Türkçe olduğunu yaz. Yabancı ad özgün yazımıyla kalır; kısaltma ve rakam okunuşuyla yazılır; modelin yanlış okuduğu kelime için tek satırlık deneme yap.

**Söz alanı:** bölüm etiketleri (`[Verse]`, `[Chorus]`, `[Bridge]`, `[Instrumental]`, `[Outro]`), geri vokal parantez içinde, sahne yönergesi yok. Çalgısal bölümün süresini ve hangi çalgının öne çıktığını etiketle yaz.

**Cover ve yeniden yorum:** telif kuralı projededir. İzin varsa özgün melodiyi koruyan cover yolu kullanılır; sıfırdan üretim başka bir şarkı çıkarır.

Deneme sırası: bir istem → iki kayıt → §4 ölçümü → kullanıcı dinler → tek değişiklik. Aynı anda iki şeyi değiştirme; hangisinin işe yaradığı anlaşılmaz.

## 4. Kaydı denetle (kullanıcıya göndermeden önce)

| Bakılan | Nasıl | Elenir |
|---|---|---|
| Süre ve yapı | `ffprobe`; bölüm sınırları için enerji ya da söz hizalaması | Erken biten, nakaratı eksik, sonu kesik kayıt |
| Söz | Konuşma tanıma dökümünü söze karşı oku | Atlanan ya da değişen satır, uydurma kelime; yanlış okunan ad |
| Düzey ve tepe | `ffmpeg -i kayit.wav -af ebur128=peak=true -f null -` | Tepe −1 dBTP üstünde; kırpılma |
| Sessizlik ve kesik | `silencedetect`; baş ve son 0,5 sn | Ortada boşluk, sonda ani kesme |
| İstenmeyen çalgı | Stem ayırma + bant enerjisi (ör. hariç tutulan synth) | Hariç tutulan ses baskın |
| Tempo ve ritim | Onset ölçümü (librosa varsa) | İstenen ölçüden belirgin sapma |

Ölçüm zayıf kaydı eler, iyi kaydı seçmez. Kullanıcıya iki aday, aynı düzeye getirilmiş kısa bölümlerle (nakarat girişi) gider; hangi ölçümlerin yapıldığı ve yapılamadığı yazılır.

## 5. Master ve teslim

- Hedef: akış platformları için −14 LUFS bütünleşik (±1), tepe en çok −1 dBTP; albümde şarkılar arası fark 1 LU içinde.
- Sıra: seçilen kayıt → gerekiyorsa düzey ve sınırlama → yeniden ölç → kullanıcı eskiyle yeniyi dinler. Ölçüyle "düzelttim" denmez; kulak onayı gelmeden eski dosya silinmez.
- Referansa göre master (matchering gibi araçlar) yalnız kullanıcının verdiği referansla ve kendi kulağıyla.
- Videoda kullanılacaksa 48 kHz; klipte ses-görüntü senkronu `yonetmen` ve projenin senkron kuralındadır.

## 6. Kayıt (şarkı başına)

Şarkı defterine: ad · söz ve beste kaynağı (kendi, anonim, kamu malı; kanıtı) · model ve sürümü · hangi plan ya da lisansla üretildiği · stil istemi ve hariç tutulanlar · seçilen kayıt · ölçümler · kullanıcı onayı ve tarihi.
Planın ticari kullanım hakkı şarkı üretilirken geçerli olandır; sonradan plan değişse de kayıt o günü gösterir.

## Yapma

- Sanatçı ya da şarkı adıyla tarz tarif etmek; yaşayan birinin sesini taklit ettirmek.
- Onaysız sözle üretim, ölçmeden "güzel oldu" demek, iki kayıttan birini kullanıcı yerine seçmek.
- Korumadaki sözü ya da besteyi "esinlenme" diye yeniden yazdırmak.
