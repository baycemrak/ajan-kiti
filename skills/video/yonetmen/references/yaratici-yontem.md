# Yaratıcı yöntem: sıradan olmayan kararı bulmak (Referans)

> Ekipteki her rol kilit an, yeni film, yeni mekân ya da "sıradan duruyor" notunda okur. Her plana uygulanmaz:
> film başına birkaç kilit karar içindir. Stil kilidi ve onaylı planlar bu yöntemin dışındadır.

## Sıra (bitiş: seçilen yön tek cümle ve tek görüntüyle anlatılıyor)
1. **Niyet.** Seyirci bu anda ne hissedecek ve neyi fark edecek? Tek cümle. Sıfat yetmez: "üzülür" değil, "gülerken birden utanır".
2. **Klişeyi boşalt.** Akla ilk gelen üç çözümü yaz. Seyircinin aklına da onlar gelir; ancak ters çevrilirse kullanılır.
3. **Üç ayrı yön kur.** Aynı fikrin üç tonu değil, üç ayrı fikir:
   - **Doğru:** öykünün en yalın, en açık hâli.
   - **Ters:** beklenenin zıddı (bağıracağı yerde fısıldar, kalabalık yerine boş oda, olay yerine sonucu).
   - **Uzak:** başka bir sanattan ödünç yapı: gölge oyununda siluet, minyatürde üst üste derinlik, meddahta tek kişinin herkes olması, mimaride eşik, müzikte sus, karikatürde tek çizgi.
   Üç yön birbirine benziyorsa çıkış noktasını dışarıdan al: `antialgorithm` skill'inin `scripts/seed.py visual` tohumu. Tohum stil kilidini ve olguyu değiştirmez.
   Her yön **gösterilebilir** yazılır: ne görülür, ne duyulur, ne eksiktir.
4. **Seç ve savun.** Ölçüt sırası: niyeti taşıyor mu → bir saniyede okunuyor mu → yalnız bu filme ve bu karaktere mi ait → elimizdeki motorla iyi yapılabiliyor mu.
   Kötü yapılacak parlak fikir, iyi yapılacak yalın fikre yenilir.
5. **Çıkar.** Seçilen andan bir öğe sil (eşya, replik, kamera hareketi, renk). Hâlâ çalışıyorsa silinmiş kalsın.
6. **Kendini çürüt.** "Bunu başka bir kanalın videosuna koysam kimse yadırgar mıydı?" Yadırgamazsa 2. adıma dön, en çok bir kez.

## Sanatçı gözü: her rolün sorduğu beş soru
- **Merkez:** bu anın tek kahramanı ne (yüz, el, nesne, ses, boşluk)? İkincisi varsa biri geri çekilir.
- **Karşıtlık:** büyük–küçük, hızlı–durgun, sıcak–soğuk, dolu–boş. Karşıtlığı olmayan an düz durur.
- **Özgül ayrıntı:** "bir mutfak" değil, "ocağın üstüne gazete serilmiş mutfak". Bir kişiyi ele veren tek ayrıntı on süsten iyidir.
- **Boşluk:** seyirciye ne bırakılıyor? Her şeyi söyleyen kare bir kez izlenir.
- **Dönüş:** bu imge filmde bir daha görünecek mi, o zaman ne değişmiş olacak?

## Film ölçüsünde
- **İmza anı:** filmde bir tane, ertesi gün anlatılacak an. Emek oraya yığılır; çevresi ona yer açmak için sadeleşir.
- **Tek bilinçli kısıt** karakter verir: hiç yüz göstermeyen sahne, tek mekân, yalnız iki renk, kırk saniye sözsüz.
- **Görsel kanca:** her karakterin tek karede komik ya da unutulmaz bir özelliği vardır; yan yana duran iki karakterin silueti zıttır.
- **Şaşırtıcı ama kaçınılmaz:** seyirci görünce "beklemiyordum", düşününce "başka türlü olamazdı" demeli.

## Kullanıcıya sunarken
Zevk kararı kullanıcınındır; ona yalnız yönetmen (ana oturum) sunar, öbür roller önerilerini yönetmene verir. Kilit kararda **iki aday** gider: doğru olan ve cesur olan; her biri tek görüntü + tek cümle neden + bedeli
(kaç yeni çizim). Önerini söyle. "Etkileyici", "özgün" deme; neyin görüneceğini söyle.
Reddedilen aday bir satırla `durum.md`'ye yazılır ki aynı fikir geri gelmesin.
