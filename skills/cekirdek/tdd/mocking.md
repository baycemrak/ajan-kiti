# Ne zaman taklit (mock) edilir

Yalnız **sistem sınırında** taklit et:

- Dış API'ler (ödeme, e-posta, kargo…)
- Veritabanı (bazen; test veritabanı daha iyidir)
- Zaman ve rastgelelik
- Dosya sistemi (bazen)

Taklit etme:

- Kendi sınıfın ve modülün
- İç yardımcılar
- Denetimin altındaki her şey

## Taklit edilebilir tasarım

Sistem sınırında arayüzü kolay taklit edilecek biçimde kur.

**1. Bağımlılığı dışarıdan ver**

Dış bağımlılığı içeride yaratma, parametre olarak al:

```typescript
// Taklidi kolay
function processPayment(order, paymentClient) {
  return paymentClient.charge(order.total);
}

// Taklidi zor
function processPayment(order) {
  const client = new StripeClient(process.env.STRIPE_KEY);
  return client.charge(order.total);
}
```

**2. Genel getirici yerine işe özgü işlevler**

Koşullu mantıklı tek genel işlev yerine her dış işlem için ayrı işlev yaz:

```typescript
// İYİ: her işlev ayrı ayrı taklit edilir
const api = {
  getUser: (id) => fetch(`/users/${id}`),
  getOrders: (userId) => fetch(`/users/${userId}/orders`),
  createOrder: (data) => fetch('/orders', { method: 'POST', body: data }),
};

// KÖTÜ: taklidin içine koşullu mantık gerekir
const api = {
  fetch: (endpoint, options) => fetch(endpoint, options),
};
```

Kazancı:
- Her taklit tek belirli biçim döndürür
- Test kurulumunda koşul yoktur
- Testin hangi uç noktayı çalıştırdığı görünür
- Uç nokta başına tip güvenliği
