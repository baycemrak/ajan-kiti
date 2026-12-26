# Log sözleşmesi

Projeye log eklerken ya da var olan logu düzeltirken okunur. Örneklerdeki adlar ve değerler uydurmadır.

## Alanlar

| Alan | Zorunlu | Kural | `log_denetle.py log` karşılığı |
| --- | --- | --- | --- |
| `zaman` (`ts`, `time`, `timestamp`) | her satır | UTC, `2026-12-01T10:00:00.123Z`; ya da epoch sayı. Saat dilimsiz yazım yasak: `2026-12-01 03:00:00` hangi 03:00? | EKSIK, ZAMAN |
| `düzey` (`level`, `severity`) | her satır | `debug` `info` `warn` `error` `fatal`. Sayısal düzey varsayılan pino ölçeğiyle okunur (30 info, 50 error); Python `logging` için `--duzey-olcegi python` (20 info, 40 error) | EKSIK, DUZEY |
| `olay` (`event`, `msg`) | her satır | Sabit, küçük harf, `ad_fiil`: `odeme_reddedildi`. İçinde kimlik, sayı, e-posta olmaz | EKSIK, TEKRAR |
| `iz_id` (`trace_id`, `request_id`) | istek içindeki her satır; hata satırında şart | Girişte üretilir ya da `traceparent`'tan alınır | IZSIZ |
| `sure_ms` | işi bitiren satır | Tam sayı milisaniye; birim adın içinde | `--alanlar sure_ms` |
| `sonuc` | işi bitiren satır | Kapalı küme: `ok`, `hata`, `zaman_asimi`, `reddedildi` | `--alanlar sonuc` |
| `servis`, `surum` | önerilir | Hangi dağıtımın yazdığı; "yayından sonra mı başladı" sorusunun cevabı | |
| `hata_turu` | hata satırı | İstisna sınıfı; ileti ve yığın izi ayrı alanda, tek satırda (`\n` kaçışlı) | |

`--alanlar` her satırda arar; "bitti" satırlarını ayrı denetlemek için önce süz:
`grep '"olay":"istek_bitti"' uygulama.log | python3 betik/log_denetle.py log - --alanlar sure_ms,sonuc`

## Örnek

```json
{"zaman":"2026-12-01T10:00:00.412Z","duzey":"info","olay":"istek_bitti","iz_id":"4bf92f3577b34da6a3ce929d0e0e4736","yol":"/sepet/onay","durum":200,"sure_ms":184,"sonuc":"ok","servis":"api","surum":"a1b2c3d"}
{"zaman":"2026-12-01T10:00:02.090Z","duzey":"error","olay":"odeme_saglayici_zaman_asimi","iz_id":"4bf92f3577b34da6a3ce929d0e0e4736","siparis_id":88213,"deneme":3,"sure_ms":5000,"sonuc":"zaman_asimi","hata_turu":"TimeoutError"}
```

Aynı bilginin kötü hâli ve bedeli:

| Yazılan | Sorun |
| --- | --- |
| `ERROR: sipariş 88213 için ödeme alınamadı (kullanıcı: a@…)` | Gruplanamaz (her satır ayrı metin), e-posta logda, iz kimliği yok |
| Çok satırlı yığın izi | Her satır ayrı kayıt olur; BICIM. Tek alana, kaçışlı yaz |
| `print("hata", e)` | Düzey yok, stdout'a gider, hata izleme görmez; PRINT (iletiyi basıp `raise`, `sys.exit` ya da `main`/`_main`/`cli` içinde `return 2` ile çıkan komut satırı aracı hariç) |
| Hem yakalayan hem üst katman logluyor | Bir hata iki-üç satır; sayım ve alarm eşiği şişer |

`log_denetle.py kod` çıktısını okurken: bir kural 10'dan çok tekrarlıyorsa ilk 3 satır ve "ve K yerde daha
(M dosya)" özeti basılır; tam liste `--hepsi`. Yüzlerce DUZ çoğu zaman tek karardır (logger yalnız metin
alıyor): satırları değil logger'ı düzelt (alan alan sarmalayıcı ya da JSON biçimlendirici). SIR satırları hiç
özetlenmez. BILGI bulgu değildir: try gövdesi tek deyimlik bilinen ayrıştırma/temizlik çağrısıdır (`JSON.parse`,
`new URL`, `parseInt`, `Number`, `unlinkSync`, `rmSync`, `process.kill`; Python `int`, `float`, `json.loads`,
`os.remove`, `os.unlink`, `shutil.rmtree`) ve hata boş geçiliyor ya da sabit döndürülüyor. Gövdede ikinci deyim,
`await` ya da argümanda başka çağrı (`JSON.parse(readFileSync(p))`) varsa YUT kalır.

## İz kimliği

W3C Trace Context `traceparent` başlığı dört alandır: sürüm (2 onaltılık hane) - iz kimliği (32) - üst
kimlik (16) - bayraklar (2). Örnek: `00-4bf92f3577b34da6a3ce929d0e0e4736-00f067aa0ba902b7-01`.
İkinci alan `iz_id` olarak loglanır. Başlık yoksa girişte rastgele 16 bayt üretilir. Kimlik kuyruğa
konan iletiye ve arka plan işine de yazılır; yoksa zincir orada kopar.

## Loga girmeyenler

Parola, parola sıfırlama bağlantısı, API anahtarı, `Authorization` ve `Cookie` başlıkları, oturum
kimliği, kart numarası ve CVV, TCKN, IBAN, e-posta, telefon, açık adres, istek ve yanıt gövdesinin tamamı,
SQL parametreleri. Yerine: iç kimlik, maskeli son dört hane (`**** 4321`), var/yok bilgisi (`token_var=true`),
uzunluk. Maskeleme logu yazan tek yerde (biçimlendirici ya da süzgeç) yapılır; çağıran her yerin hatırlaması
beklenmez. Hata izleme aracına giden istisna iletisi de aynı kurala tabidir.

`log_denetle.py` yalnız **ada** bakar (`token`, `sifre`, `eposta`…): adı `veri` ya da `govde` olan
değişkendeki parolayı göremez. Başlıkların tamamı (`req.headers`), `logger.bind(...)` ve `logger.child(...)`
bağlamı da taranır. Log dosyası kipi değerde (metin ya da sayı) e-posta, sağlaması tutan TCKN ve TR IBAN,
`Bearer …` ve JWT, metne gömülü `parola=…` / `token: …` çiftlerini arar; bunların dışındaki kişisel veriyi
(ad, adres, telefon) aramaz. Tekrar eden hata iletilerinin özetini basar (rakamlar ve `ad=değer` değerleri
gizli, 60 karakter): özet yine de ad-soyad taşıyabilir, çıktı başka yere taşınmadan önce temizlenir.

## İskelet

Python (standart `logging`; ek paket yok):

```python
import json, logging, datetime

class JsonBicim(logging.Formatter):
    def format(self, k):
        d = {"zaman": datetime.datetime.fromtimestamp(k.created, datetime.timezone.utc).isoformat().replace("+00:00", "Z"),
             "duzey": k.levelname.lower(), "olay": k.getMessage()}
        d.update(getattr(k, "alanlar", {}))
        if k.exc_info:
            d["hata_turu"] = k.exc_info[0].__name__
            d["yigin"] = self.formatException(k.exc_info)
        return json.dumps(d, ensure_ascii=False)

# kullanım: logger.info("siparis_olusturuldu", extra={"alanlar": {"iz_id": iz, "siparis_id": sid}})
```

Node: kurulu bir JSON logger varsa (ör. pino) o kullanılır; yoksa `console.log(JSON.stringify({...}))`
tek bir `log(duzey, olay, alanlar)` işlevinin içinde durur. Logger kurulu değilken yeni paket eklemek bir
karardır; gerekçesi yazılır.

## Saklama

Kaç gün saklandığı, kimin okuyabildiği ve nasıl silindiği yazılı olur. Kişisel veri içeren log için
saklama süresi hukuki bir sorudur; bu belge süre önermez.

## Kaynaklar

- W3C Trace Context (Level 1, Recommendation, 23.11.2021), `traceparent` biçimi ve örnek değer:
  https://www.w3.org/TR/trace-context/ — erişim 26.12.2026.
- TCKN ve IBAN sağlama kuralları betikte hafızadan uygulandı; resmî belgesi açılmadı (**doğrulanmadı**).
  Etkisi: kural yanlışsa PII bulgusu kaçar ya da fazla çıkar; başka hiçbir denetimi etkilemez.
