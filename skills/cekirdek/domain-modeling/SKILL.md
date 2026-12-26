---
name: domain-modeling
description: "Projenin alan modelini kurar ve keskinleştirir: terimleri sorgular, sözlüğü (GLOSSARY.md) ve mimari karar kaydını (ADR) yazar. Kod tabanının terimleri tartışılırken, \"sözlüğe yaz\", \"terimleri netleştir\", \"GLOSSARY.md'ye ekle\", \"ADR yaz\", \"karar kaydı aç\" dendiğinde kullan. English: build and sharpen a project's domain model - discussing codebase terminology, writing or editing a GLOSSARY.md, recording or editing an ADR."
---

# Alan modelleme

## Yerel kapsam

Projenin var olan sözlüğü ve karar belgeleri aşağıdaki örnek yollardan önce gelir. Yarışan bir sözlük
açma; var olanı güncelle. Yalnız denetim istenen işte terim çelişkisini raporla; karar yazma, iş
kuralını sessizce değiştirme. Yalnız kullanıcıyla gerçekten üzerinde anlaşılan kararları kaydet. Köken:
`ajan-kiti/KAYNAKLAR.md`; bu bölüm yerel uyarlamadır.
`docs/glossary.md` ve `docs/adr/` tutan projelerde sözlük ve ADR yeri olarak onları kullan.

Tasarlarken projenin alan modelini etkin biçimde kur ve keskinleştir. Bu *etkin* disiplindir: terimleri
sorgulamak, uç durum senaryoları uydurmak, sözlüğü ve kararları netleştikleri anda yazmak. (`GLOSSARY.md`'yi
sözcükler için yalnızca *okumak* bu skill değildir: o, her skill'in yapabileceği tek satırlık bir
alışkanlıktır. Bu skill modeli tüketirken değil, değiştirirken kullanılır.)

## Dosya yapısı

Çoğu depoda tek bağlam vardır:

```
/
├── GLOSSARY.md
├── docs/
│   └── adr/
│       ├── 0001-event-sourced-orders.md
│       └── 0002-postgres-for-write-model.md
└── src/
```

Kökte `GLOSSARY-MAP.md` varsa depoda birden çok bağlam vardır. Harita her birinin nerede durduğunu
gösterir:

```
/
├── GLOSSARY-MAP.md
├── docs/
│   └── adr/                          ← system-wide decisions
├── src/
│   ├── ordering/
│   │   ├── GLOSSARY.md
│   │   └── docs/adr/                 ← context-specific decisions
│   └── billing/
│       ├── GLOSSARY.md
│       └── docs/adr/
```

Dosyaları gerektiğinde oluştur: yalnız yazacak bir şeyin olduğunda. `GLOSSARY.md` yoksa ilk terim
netleştiğinde oluştur. `docs/adr/` yoksa ilk ADR gerektiğinde oluştur.

## Oturum sırasında

### Sözlüğe karşı sorgula

Kullanıcı `GLOSSARY.md`'deki dille çelişen bir terim kullandığında hemen söyle. "Sözlüğün 'iptal'i X
diye tanımlıyor, ama sen Y demek istiyor gibisin. Hangisi?"

### Bulanık dili keskinleştir

Kullanıcı belirsiz ya da birden çok anlam yüklenmiş bir terim kullandığında kesin, tek bir terim öner.
"'Hesap' diyorsun: Müşteri'yi mi kastediyorsun, Kullanıcı'yı mı? Bunlar ayrı şeyler."

### Somut senaryoları konuş

Alan ilişkileri konuşulurken onları belirli senaryolarla zorla. Uç durumları yoklayan ve kullanıcıyı
kavramların sınırında kesin konuşmaya iten senaryolar uydur.

### Kodla karşılaştır

Kullanıcı bir şeyin nasıl çalıştığını söylediğinde kodun aynı şeyi söyleyip söylemediğine bak. Çelişki
bulursan ortaya koy: "Kodun Sipariş'i bütünüyle iptal ediyor, ama az önce kısmi iptalin mümkün olduğunu
söyledin. Hangisi doğru?"

### GLOSSARY.md'yi anında güncelle

Bir terim netleştiğinde `GLOSSARY.md`'yi orada güncelle. Biriktirme; olduğu anda yaz. Biçim:
[GLOSSARY-FORMAT.md](./GLOSSARY-FORMAT.md).

`GLOSSARY.md`'de uygulama ayrıntısı hiç bulunmaz. `GLOSSARY.md`'yi şartname, karalama defteri ya da
uygulama kararları deposu olarak kullanma. Sözlüktür, başka bir şey değil.

### ADR'yi idareli öner

ADR oluşturmayı yalnız üçü birden doğruysa öner:

1. **Geri alması zor**: sonradan fikir değiştirmenin bedeli hatırı sayılır
2. **Bağlam olmadan şaşırtıcı**: ilerideki okur "neden böyle yapmışlar?" diye soracak
3. **Gerçek bir ödünleşimin sonucu**: gerçek seçenekler vardı ve birini belirli nedenlerle seçtin

Üçünden biri eksikse ADR'yi geç. Biçim: [ADR-FORMAT.md](./ADR-FORMAT.md).
