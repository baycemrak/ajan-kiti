---
name: dopamin
description: Videoları (uzun belgesel, bilgi Shorts'u, açıklayıcı ve hikâye videoları) sonuna kadar izleten belirsizlik ve ritim yönetmenliği — önce anlatım sınavı (insan ve engel, birebir alıntıyla oha, dönen nesne, ödeme), sonra saniye saniye sıkılma/kırmızı tarama, başa risk + büyük soru + ters köşe + yeniden kanca (re-hook) kurgusu ve zaman kodlu mikro-yönetmenlik (kamera hareketi, müzik kesilmesi / hard drop, canlı çizim ve görsel vuruş); kısa videoda kanca denetimi (görüntü, söz, ekran yazısı, ses katmanları ayrı). Her belgesel ve bilgi videosu (uzun ve Shorts) ve "izleyici sıkılıyor", "donuk duruyor", "izletmiyor", "anlatım sıkıcı", "dopamin", "tutma oranı", "kancayı denetle" dendiğinde kullan. Sahte clickbait üretmez; gerilimi gerçek hikâyedeki belirsizlikten kurar.
---

# Dopamin — Belirsizlik ve İzletme Yönetmenliği

İzleyici cevabı hemen alırsa ya da sonraki 5 saniyeyi tahmin ederse çıkar. Ritim bunu tek başına çözmez: her 5 saniyede
görsel olayı olan ve olguları doğru filmler de "sıkıcı" diye reddedildi. Bu yüzden **önce anlatım, sonra ritim**.

> **Sert sınır:** Uydurma dram, sahte "ŞOK OLACAKSINIZ!" ve gerçeği çarpıtma yasaktır. Risk, soru ve ters köşe gerçek
> hikâyedeki somut olgudan, çelişkiden ve insan hatasından çıkar.

Projenin kural defteri varsa önce o okunur; senaryo kapısı oradadır.

## 1. Anlatım sınavı (veto hakkı var)

Yalnız **izleyicinin duyacağı metne** ve içindeki görüntü notuna bak. Plan, döngü tablosu ve üretenin notu kanıt değildir: tabloya
yazılmış soru, izleyicinin sorduğu soru değildir. Her satırın kanıtı zaman kodu ve metinden **birebir alıntıdır**; alıntılayamadığın
madde KALDI'dır. Ohasız tek bölüm de B'yi düşürür. A'da varsayımsal figür tek başına yetmez;
gövdede en az bir gerçek kişinin sahnesi de olur.

| # | Sınama | GEÇTİ | KALDI |
|---|---|---|---|
| A | **İnsan ve engel** | Adı ya da rolü belli biri, belli bir yerde bir şey ister, engele çarpar, karar verir. Uzun videoda ilk dakikada başlar ve gövdenin çoğunu böyle sahneler taşır | Kurumlar, tarihler, isimler, açıklamalar sıralanır; insanlar yalnız adıyla geçer |
| B | **Oha** | Her bölümde, bağlamı bilmeyen birine akşam aynen anlatılacak bir cümle var | "İlginç bilgi" var ama tek başına söylenince kimse şaşırmıyor |
| C | **Taşıyıcı** | Somut bir nesne, kişi ya da benzetme açılışta (uzunda ilk 45 sn) görünür, her dönüşünde değişir, sonda iş görür | Yok, geç gelir, süs olarak tekrarlanır ya da her bölüm yeni benzetme açar |
| D | **Zincir** | Her bölüm öncekinin sonucu ("ama", "bu yüzden"). Bölümü çıkarınca final bozulur | "Bir de şu var"; çıkarılabilen bölüm |
| E | **Gerçek merak** | Soru olaydan doğar: izleyici ne olacağını bilmek ister | Merak seyirciye sorulan sorularla kurulur ("biliyor musunuz", "tahmin edin", "değil mi"); bunlar açık döngü sayılmaz |
| F | **Ödeme** | Son bölüm önceden kurulmuş bir şeyi yeni bir olay ya da ironiyle öder. Cevap gerçekten bilinmiyorsa bunu baştan söz olarak kurar | Aynı fikri yeniden söyler, öğüt ya da soyut soruyla biter |

**Shorts'ta:** A bir insan ya da kurumun tek somut hamlesidir, B filmde bir kezdir, C tek nesne ya da sayaçtır; D bölüm yerine cümleden
cümleye bakılır; F başa dönen son cümle olabilir, soruysa ilk karedeki somut nesneye bağlanır.

**Hüküm (ÖYKÜ):** önce kusurun yerini ayır.
- **Omurga** A, C, F'dir; bütün metne bakar. Biri KALDI → REVİZE, ikisi ya da üçü KALDI → REVİZE (yeniden kur): metin baştan yazılır, §2–3 ile yamanmaz.
- **Bölüm** B, D, E'dir. Omurga sağlamken kusur bölümlerin yarısından azındaysa → REVİZE (küçük): yalnız o bölümler yeniden kurulur ya da
  çıkar, gerisi kilitlenir. Yarısı ve fazlasıysa → REVİZE (yeniden kur).
- Hepsi geçti → GEÇTİ. Kaç bölümden kaçının kaldığını rakamla yaz.

**Kanca, bakış açısı ya da son cümle zayıfsa** → [`references/kanca-ve-bakis.md`](references/kanca-ve-bakis.md): dört hastalık teşhisi, sıradan olmayan açı
bulma hamleleri, son cümleyi önce yazma. Metin yazılmadan önce §1–2, kanca adayları çıkınca §3.
Kısa videoda kanca görüntü, söz, ekran yazısı ve ses olarak ayrı yazılır → aynı dosya §5; sayfayı `python3 betik/kanca.py` denetler.

## 2. Kırmızı tarama (ritim)

Sayıların tek yeri bu tablodur; belgesel ve açıklayıcı içindir. Öykülü çizgi filmde tutuş ve oyunculuk önce gelir (`montaj-ses.md`).
Sınırı aşan her aralığı zaman koduyla **KIRMIZI** işaretle.

| Ölçü | Uzun video | Shorts |
|---|---|---|
| Kanca | ilk 8 sn'de somut risk, çelişki ya da soru; kapaktaki vaat ilk 30 sn'de; giriş yok | ilk kare + ses + söz |
| Yeni görsel olay | en geç 4–6 sn | en geç 2–3 sn |
| Yeni soru ya da dönüş açmayan bilgi | en çok 25–40 sn | en çok 10–15 sn |
| Yeniden kanca | bölüm geçişinde (~60–90 sn); 3. ve 6. dakikada güçlü | 12–18 sn |
| Nefes | 10–15 sn yoğun akıştan sonra 2–3 sn tek odak | bir kez, ters köşeden önce |
| Müzik | ters köşeden 0,3–1,2 sn önce susar; baştan sona aynı akmaz | aynı |

Yalnız metin varken görsel olay ve müzik satırları **BEKLİYOR** olur; metnin hükmünü düşürmez. Tek kırmızı bir nottur, ret değildir.

## 3. Yeniden kurgu: dört kaldıraç
1. **Risk:** somut bir kişi + kaybedeceği gerçek şey + zaman baskısı.
2. **Büyük soru:** ilk 15 saniyede tek merkez soru; cevabı sona kalır, ara sorular yolda kapanır.
3. **Ters köşe:** izleyiciye A'yı bekletip gerçek B'yi göster.
4. **Yeniden kanca:** küçük soruyu kapatan cümle daha büyüğünü açar.

## 4. Zaman kodlu yönetmen tablosu
Her kritik vuruş için: `zaman · tür · somut aksiyon`.
- **Kamera:** `zoom 1.00→1.12`, bölünmüş ekran, büyüteç, `iris_zoom`.
- **Müzik kes:** kaç saniye, sessizlikte hangi tek ses kalır.
- **Görsel vuruş:** gerçek foto/klip ya da belge, üstünde canlı çizim, 2–5 kelimelik yazı.

Görüntü kuralları:
- **Sesi kapatınca da anlaşılsın.** Ekran sözü tekrarlamaz; kanıtlar ya da ekler: gerçek görüntü, diyagram veya kısa yazıdan o an işe yarayanı seç.
- **Şablon görünme.** Şerit, çember, ok, mühür araçtır; her sahnede aynı üçlü dönerse kendisi donukluk olur. Aynı düzen art arda üç kez gelmez.
