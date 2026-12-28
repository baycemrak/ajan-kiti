# "Gerçekçi yap": kodla kurulan 3B sahnede 12 basamak

"Gerçekçi yap" tek başına bir şey söylemez; eksik olan basamağı bul, onu yap. Blender, three.js ve oyun motorlarında geçerlidir.
Kaynak: instagram.com/reel/DhdNeCmgVjq ve bağlantısındaki komut sayfası (28.12.2026'da okundu; lisans yazmıyor, metin alınmadı, yöntem kendi sözümüzle).
**[ek]** işaretliler kaynaktan değil, kitin ve projelerin kendi derslerinden. İlk deneme: bir yatak filminin tek oda karesi (Blender, 29.12.2026), 4–8 ve 11–12; ayrıca 2,5 sn'lik hareketli deneme yapıldı; bütün bir filmde denenmedi.

## Önce: istek gerçekten bu mu?
- **Kodla 3B** (Blender, three.js): aşağıdaki merdiven.
- **Görsel ya da video modeli** (Flow, Omni, Veo…): merdiven uygulanmaz; `yonetmen` → `references/uretken-cizim-video.md`.
- **2B çizgi film, boyalı film:** stil kilidi kazanır; merdiven uygulanmaz, bitmiş kareye parlama ve bulanıklık bindirilmez.

## Çalışma biçimi
1. Şu anki sahneden sabit kamerayla kare al, bak, eksik basamakları yaz. Zaten iyi olan basamağı atla.
2. Sırayla git, her turda tek basamak. Her basamak tek ayarla açılıp kapansın (`BASAMAK = 0..12`); bozanı bulmak kolaylaşır.
3. Her basamaktan sonra aynı kamerayla yeni kare, öncekiyle yan yana. Fark görünmüyorsa ayarı güçlendir ya da basamağı çıkar.
4. **[ek]** 5. basamaktan sonra tek kareyi kullanıcıya göster; model ve malzeme beğenilmeden ışık ve renge emek harcanmaz.

## Merdiven

| # | Basamak | Neyi düzeltir | Nasıl | Geçme şartı |
|---|---|---|---|---|
| 1 | Displacement | Dümdüz su, zemin, dağ | Köşeleri gerçekten oynat; iri ve ince dalga üst üste; ağ yakında sık, uzakta seyrek | Ufuk ve kıyı çizgisi düz değil |
| 2 | Gerçek model | Kutudan karakter, eşya | Gerçek oran: ana gövde → ikincil parça → küçük ayrıntı; Blender'da kur, three.js'e GLB ver | Siluet birkaç açıdan tanınıyor |
| 3 | Instancing | Boş sahne | 3–5 farklı kalıp, çok kopya; boy, dönüş, aralık tohumlu rastgele | Ön, orta ve arka planda bir şey var; özne kapanmıyor |
| 4 | Normal map | Plastik gibi pürüzsüz yüzey | Malzemeye özgü doku (pul, dokuma, çatlak, su kırışığı); iri + ince iki ölçek | Yandan ışıkta pürüz okunuyor |
| 5 | PBR | Her şey aynı maddeden | Renk, roughness, metalness ayrı ayrı; ikisini lekeyle boz | Kumaş mat, ıslak yer parlak; tek renk yüzey yok |
| 6 | Shadow map | Havada duran nesne | Ana ışıktan gölge; öznenin çevresinde keskin | Her nesne yere ya da suya basıyor; gölge titremiyor |
| 7 | Ambient occlusion | Aydınlık köşe ve temas yeri | Girinti, dip ve birleşim hafif koyulaşır | Açık yüzey kirli görünmüyor |
| 8 | HDRI | Düz renk gök, yapay ışık | Gökyüzü sahneyi aydınlatır, suda ve metalde yansır | Güneş ışığının yönü ve rengi gökteki güneşle aynı |
| 9 | Atmosfer | Uzak dağ yakın kadar net | Uzaklıkla artan pus; rengi gökten, güneş tarafı sıcak | Katmanlar ayrılıyor, yakın nesne net |
| 10 | Parçacık | İz bırakmayan hareket | Köpük, toz, sis, kıvılcım; yalnız temas yerinden, hıza göre çoğalır | Kaynağı belli, yumuşak kayboluyor |
| 11 | Bloom | Parlamayan ışık kaynağı | Eşik yüksek; yalnız güneş, fener, parlak yansıma | Görüntünün geneli sislenmiyor |
| 12 | Renk | Ham render görünüşü | Gölge hafif soğuk, ışık hafif sıcak, biraz karşıtlık, çok az kenar karartma ve gren | Ten ve ana nesnenin rengi bozulmadı |

**En büyük sıçramalar** (reel'in karelerinde gözle, ölçüm değil): 2 gerçek model · 5 PBR · 8 HDRI. Zaman azsa önce bunlar.

## Tuzaklar
- 11 ve 12'ye erken geçmek: parlama ve renk kötü modeli kurtarmaz.
- Boş sahneye efekt eklemek: önce 3.
- Hepsini tek turda yapmak: bozulunca nedeni bulunmaz.
- Yalnız durağan kareye bakmak: hareket hâlinde titreme, iç içe geçme, havada duran nesne aranır.
- **[ek]** Gerçekçilik kadrajın yerine geçmez: "sinematik" istenince önce kamera, derinlik, mizansen.
- **[ek]** Işık ve parlama hızlı yanıp sönmez; değişim en az ~1 sn. Küçük pano kusuru saklar: 4K kareden 1:1 kesite bak.
- **[ek]** Ölçek gerçek olsun (1 birim = 1 m) ve kenarlar pahlansın; kusursuz keskin kenar hemen yapay durur.

- **[ek]** Ürün sahnesinde ışık ürün ayrıntısını silmesin: güneş lekesi beyaz yatağın kapitonesini düzleştirdi. Her ışık turunda ürünün dokusu önceki kareyle karşılaştırılır.
- **[ek]** AgX parlak sarıyı beyaza kaydırır: abajur ve alev gibi renkli ışık kaynakları görünüm değişince yeniden ayarlanır.
- **[ek]** Hav ve çim, ürünün ayağını ya da temas yerini kapatmasın: önce kısa kur (halıda 6 mm iyi, 13 mm fazla geldi).
- **[ek]** Hav ve çim harekette kaynar (her karede tüyler başka görünür). Örnek artırmak az işe yarar (64 → 512, uyarlamalı örnekleme kapalı: 7,4 → 4,2), kalın tüy de çözmez. Sabit düz zeminde ucuz çare: komşu 5 kareyi zemin düzleminde hizalayıp yalnız maske içinde ortalamak (6,3 → 1,3). Örnek kod: Niron 07-scarface-set `5-gercekci-deneme/hali_sakin.py`.

## Motora göre [ek]
- **Blender Cycles:** gölge ve köşe koyuluğu ışıktan kendiliğinden gelir; 6 ve 7 ayrıca eklenmez, yalnız denetlenir. Eevee'de ayarları kontrol et.
- **three.js:** HDRI `RGBELoader` (yeni sürümlerde `HDRLoader`) + `PMREMGenerator` → `scene.environment`; kopya `InstancedMesh`; AO `GTAOPass`; parlama
  `UnrealBloomPass`; sonda `OutputPass`. Adlar 0.170 ve 0.187 paketinde görüldü; projedeki sürüme bak.
- **Kare kare render edilen film:** parçacık ve dalga `t`'nin saf işlevi, rastgelelik tohumlu; önceki kareden değer taşınmaz.
- **Doku, model, HDRI:** önce projede indirilmiş olana bak; yenisi kullanıcı onayıyla ve lisansı kaynak kaydına yazılarak.
- Malzeme değerleri: `rehberler/realistic-style/REHBER.md`. Oyunda her basamaktan sonra kare hızını ölç.
