# Fikir hattı: sütun, matris, maden, sınama, takip (Referans)

> "Ne çeksek", "fikir kalmadı", "bu hafta ne paylaşalım", "fikirler birikti ama çekilmiyor" dendiğinde oku. Fikir üretmek kolay taraftır;
> bu sayfa fikri **daraltan** ve **eleyen** düzeni kurar. Puanlama burada yinelenmez: `rehberler/youtube/idea-generation.md`.
> Yöntemin kaynağı vyralcontent/content-skills (MIT), Türkçe yeniden yazıldı. İzlenmeyi artırdığı ölçülmedi; kanalın kendi verisi kazanır.

## 1. Sütunlar (3–5)
Sütun, kanalın tekrar tekrar döndüğü konu alanıdır. Boş sayfa fikir üretmez, kısıt üretir; ilk kısıt sütundur.
- Her sütun aynı izleyiciye seslenir ve tek cümleyle söylenir ("gündelik nesnelerin tuhaf tarihi").
- Üçten azsa kanal tek konuya sıkışır, beşten çoksa izleyici neye abone olduğunu bilmez. Projenin kural kitabı sütunları saymışsa o geçerlidir.
- Sınama: her sütuna beş dakikada on başlık yazılamıyorsa sütun dardır ya da gerçekte bilinmiyordur.
- Uzun video kanalında sütun tasarımı ve konum: `rehberler/youtube/channel-strategy.md`.

## 2. Sütun × biçim matrisi
Konu ne anlatıldığıdır, biçim nasıl anlatıldığı. "Fikir yok" çoğu zaman konu değil **açı** eksiğidir.
Satırlara sütunları (ya da alt konuları), kolonlara kanalın gerçekten çekebildiği biçimleri yaz; her hücreye tek cümle.

| | nasıl yapılır | herkes yanlış biliyor | bedeli neydi | öncesi / sonrası | sıralama | yeni başlayanın hatası | perde arkası |
|---|---|---|---|---|---|---|---|
| sütun 1 | | | | | | | |
| sütun 2 | | | | | | | |
| sütun 3 | | | | | | | |

- Biçim adları örnektir; kanalın çekemediği biçim kolondan çıkar, çekebildiği eklenir.
- Dolan her hücre aday olur; aynı biçim art arda kullanılmaz (her videoya aynı iskelet kanalı şablona çevirir).
- Tek güçlü fikir, satır boyunca yürütülerek beş ayrı açıya bölünür: deneyen, itiraz eden, derleyen, öğreten, öykü anlatan.

## 3. Haftalık maden (30 dakika, haftada bir)
Kaynakların dökümü `idea-generation.md` → "Ideation Sources"; burada yalnız haftalık iş listesi var. Her maddeden en az bir satır not çıkar.
- [ ] Son üç paylaşımın yorumları: sorular, itirazlar, "bir de şunu anlat" istekleri. Yorum sahibinin adı kaydedilmez, yalnız cümlenin özü.
- [ ] İzleyicinin bulunduğu iki forum ya da topluluk, "en çok beğenilenler" sırasıyla: hangi soru yıllardır dönüyor?
- [ ] Arama otomatik tamamlama: bir tohum söz + alfabenin harfleri; çıkan öneriler izleyicinin kendi kelimeleridir.
- [ ] Rakip aykırıları: kanalın kendi ortalamasını kat kat aşan videolar. Ölçüsü ve betiği `yt-viral` skill'inde; burada yinelenmez.
- [ ] Kendi verin: geçen ayın en çok izlenen ve en çok kaydedilen işi; hangi sütun, hangi biçim?

Yakalama ile seçme ayrı işlerdir: hafta içinde ham not hızlıca bir deftere düşer, tabloya yalnız §4'ü geçen girer.
Rakipten alınan şey yapıdır (açı, biçim); cümlesi, karesi ve kapağı kopyalanmaz.

## 4. 60 saniyede üç kanca
Fikri tek cümleyle söyle, süreyi başlat, **birbirinden farklı** üç kanca yaz.
- Üçü de yazılamıyorsa ya da üçü de sönükse sorun kancada değil fikirdedir: fikir bırakılır ya da açısı değişir (§2).
- Biri keskinse fikir geçer; o kanca tabloya yazılır. Eş anlamlı üç cümle tek kanca sayılır (`dopamin` → `references/kanca-ve-bakis.md` §3).
- Kanca, bitmiş fikre sonradan takılan süs değildir; fikrin yaşayıp yaşamadığını gösteren ilk sınamadır.

Geçen fikir sonra puanlanır: `idea-generation.md` → "Scoring Rubric" (25 üzerinden) ve çekirdek / ara sıra izleyen / yeni izleyici sorusu.
Oradaki örnek sayılar ve kişisel deneyim cümleleri alınmaz; yalnız ölçüt.

## 5. Tek satırlık fikir özeti
Yazıma geçmeden önce fikir şu dört parçayla tek satıra iner; biri boşsa fikir yazılmaya hazır değildir.
```
KANCA: <ilk cümle>  ·  ÖDEME: <izleyici sonunda ne öğrenir ya da görür>  ·  BİÇİM: <matristeki kolon>  ·  SÜRE: <hedef saniye ya da dakika>
```
Ödeme kancanın açtığı soruyu kapatır; kapatamıyorsa kanca yalan söylüyordur. Olgu taşıyan fikirde kaynağın adresi satırın yanına yazılır.

## 6. Takip tablosu ve 90 günlük son kullanma
Tablo sekmeyle ayrılmış düz metindir (`fikirler.tsv`); altı sütun, fazlası isteğe bağlı:
```
fikir	sütun	biçim	kanca	durum	son
Yüzen taş	bilim	herkes yanlış biliyor	Bu taş suya atılınca batmıyor.	bekliyor	2030-06-01
```
- `durum`: bekliyor → yazıldı → çekildi → yayında; vazgeçilen `arşiv`. `son`: satıra son dokunulan gün (YYYY-AA-GG).
- **Son kullanma:** yayında ya da arşivde olmayan satıra 90 gün dokunulmadıysa o hafta yazılır ya da tek cümle nedenle arşive alınır.
  Biriken liste, kaybedilen birkaç fikirden pahalıdır; neden cümlesi fikrin başka açıyla dönmesine yeter.
- Yayımlanan satıra bir hafta sonra tek cümle eklenir: ne tuttu, ne tutmadı (veri `yt-retention`, `ig-audit`).
- Denetim: `python3 betik/fikir.py fikirler.tsv` boş kancayı, boş biçimi, 90 günü geçen satırı, yinelenen kancayı ve bozuk tarihi gösterir
  (`--gun` ile süre, `--bugun` ile tarih değişir). Betik düzeni denetler; fikrin iyi olduğunu söylemez.
