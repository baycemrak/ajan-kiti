---
name: web-ui-standard
description: "Frontend arayüz standardı — animasyon kütüphanesi seçimi (Motion), hazır bileşen kaynağı politikası (shadcn/ui, 21st.dev), yapıştırılan kodun denetim listesi ve üçüncü parti skill/MCP kurulum güvenliği. Kullan: animasyon/geçiş/hareket eklerken, dışarıdan bileşen kodu alırken, yeni frontend projesi kurarken, 'hangi animasyon kütüphanesi', 'bu bileşeni ekle', 'şu siteden aldım' denince. Frontend stack policy: animation library choice, third-party component vetting, skill/MCP install safety."
---

# Web UI Standardı

İş uygulamaları, iç paneller ve ileride kurulacak siteler için ortak
frontend kararları. Amaç: her projede aynı tartışmayı baştan yapmamak.

Kitin kurduğu çalışma disiplini (`global/DISIPLIN.md`, bölüm 0–9; kurulumda `~/.claude/CLAUDE.md` ve
`~/.codex/AGENTS.md` içine yazılır) bu dosyayı **ezer**. Çakışma olursa disiplin kazanır.

---

## 1. Animasyon: Motion

**Karar: React/Next.js projelerinde animasyon için [Motion](https://motion.dev) kullan.**
(Eski adı Framer Motion. Çekirdek MIT, ücretsiz.)

```bash
npm install motion
```

```tsx
import { motion } from "motion/react"
```

**Neden bu, GSAP değil:** React ekosisteminde Motion bileşen yaşam döngüsüne bağlanır
(mount/unmount, layout değişimi). GSAP zorunlu imperatif ref yönetimi getirir.
`ui-ux-pro-max` skill'i GSAP preset'leri önerir — **React projelerinde o preset'leri
Motion karşılığına çevir, iki kütüphaneyi birden kurma.**

**Motion+ (ücretli hazır bileşen + eğitim paketi) yalnız kullanıcı onayıyla.** Çekirdek kütüphane
zaten yeterli. Bir ihtiyaç somutlaşmadan önerme.

### Animasyon kuralları (bunlara uymayan animasyon eklenmez)

| Kural | Neden |
|---|---|
| `prefers-reduced-motion` desteklenecek | Erişilebilirlik. Vestibüler rahatsızlığı olan kullanıcı için hareket zarar verir |
| Süre 150–300ms | Daha uzunu yavaş hissettirir, daha kısası fark edilmez |
| Sadece `transform` ve `opacity` anime et | `width/height/top/left` layout thrash → jank |
| Animasyon anlam taşımalı | Sırf dekoratif hareket gürültüdür; nereden nereye gidildiğini göstermeli |
| Çıkış girişten hızlı | Kullanıcı gitmeye karar vermiş, bekletme |

Reduced-motion'ı proje kökünde bir kez çöz:

```tsx
import { MotionConfig } from "motion/react"

<MotionConfig reducedMotion="user">{children}</MotionConfig>
```

**Disiplin §2 (Simplicity First) hatırlatması:** Animasyon eklemek istenmediyse ekleme. "Daha canlı olsun" diye
kendiliğinden hareket eklemek, istenmemiş özelliktir.

---

## 2. Hazır bileşen kaynağı

**Öncelik sırası:**

1. **Projede zaten var olan bileşen** — önce ara. En iyi bileşen yazmadığındır.
2. **shadcn/ui** — projede kuruluysa birincil kaynak. Kod senin, bağımlılık değil.
3. **21st.dev** — *ilham ve referans* katmanı. Ücretsiz katman günde 2 kopya;
   **ücretli katman yalnız kullanıcı onayıyla; kendiliğinden önerme.**
4. Sıfırdan yaz.

### Dışarıdan kod yapıştırma denetim listesi

21st.dev, v0, blog, herhangi bir yerden gelen bileşen kodu için — yapıştırmadan önce:

- [ ] **Yeni bağımlılık getiriyor mu?** Getiriyorsa kullanıcıya sor. Sessizce `npm install` yapma.
- [ ] **Ağ çağrısı / analytics / dış URL var mı?** Varsa çıkar veya sor.
- [ ] **Projenin tasarım token'larını kullanıyor mu**, yoksa ham hex mi gömüyor?
      Ham hex'i token'a çevir — yoksa tema tutarlılığı bozulur.
- [ ] **Erişilebilirlik:** focus ring duruyor mu, `aria-label` var mı, klavye ile çalışıyor mu?
      Topluluk bileşenlerinde en sık eksik olan budur.
- [ ] **Boyut:** tek bir buton için 300 satır geldiyse gerekeni al, gerisini atma listesine yaz.

Bu kod artık **senin bakım yükün.** Kütüphane değil, kopya. Buna değer mi diye bir kez düşün.

---

## 3. Üçüncü parti skill / MCP kurulum güvenliği

**Kurulum yolu: doğrudan kaynak repodan veya resmi marketplace'ten. Aracı CLI'lardan değil.**

⛔ **Şu komut kalıbını çalıştırma:**

```
npx <herhangi-bir-paket> --skill ... --yes
```

`--yes` = "sormadan kur". Ne indirdiğini görmeden `~/.claude` altına prompt, agent ve MCP
yazar. Özellikle `aitmpl.com` / `claude-code-templates` paketi bu kalıbı önerir —
tek bakımcılı, `package.json`'ında `repository` alanı yok, kaynak doğrulaması zor.
**Kullanılmıyor.**

En kritiği: bu kalıpla önerilen MCP'ler (`github-integration`, `postgresql-integration`,
Gmail, Drive) **token ve veritabanı kimlik bilgisi** ister. Denetlenmemiş kaynaktan gelen
MCP'ye kimlik bilgisi verilmez.

### Yeni bir skill/MCP kurulmadan önce

1. Kaynak repoyu klonla, `~/.claude`'a kopyalamadan **önce** oku.
2. Script varsa import'larına bak: ağ (`urllib/requests/socket/http`), `subprocess`,
   `eval/exec` — hepsi kırmızı bayrak. Yoksa yeşil.
3. Projeye/ana dizine **dosya yazan** özellikleri tespit et, varsayılan kapat.
4. Yıldız sayısına güvenme. Yıldız/watcher oranı 50'nin çok üstündeyse (ör. 110k yıldız /
   486 watcher) metrik şişirilmiş olabilir. **İçeriği oku, sayıyı değil.**
5. Bulguları kullanıcıya raporla, sonra kur.

---

## 4. Araçların çözmediği şey

Yukarıdaki hiçbir araç bir siteyi "üst sınıf" yapmaz. Bunlar görsel katmandır ve iyi bir
temeli ~%20 iyileştirir; kötü temeli kurtarmaz. Asıl belirleyiciler:

- **Gerçek metin.** Lorem ipsum'la hiçbir tasarım sistemi işe yaramaz.
- **Gerçek görsel varlık.** Ürün fotoğrafı ile stok görsel arasındaki fark,
  84 stil arasındaki farktan büyüktür.
- **Performans.** LCP ve CLS. Animasyon eklerken ilk bozulan şey budur — ekledikten sonra ölç.
- **Tek tutarlı tipografi ölçeği.** Beş farklı font boyutu, seksen dört stilden değerlidir.

Yeni bir site işine başlarken bu dördünü kullanıcıya hatırlat; hangisinin hazır olmadığını sor.

---

## İlgili

- `~/.claude/skills/ui-ux-pro-max/SKILL.md` — stil/palet/tipografi veritabanı (kapılı)
- `global/DISIPLIN.md` (kurulumda `~/.claude/CLAUDE.md` içine yazılır) — çalışma disiplini, bölüm 0–9 (bu dosyayı ezer)
