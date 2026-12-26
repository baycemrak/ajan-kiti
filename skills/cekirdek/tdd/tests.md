# İyi ve kötü test

## İyi test

**Entegrasyon tarzı:** iç parçaların taklidiyle değil, gerçek arayüzden sınar.

```typescript
// İYİ: gözlenebilir davranışı sınar
test("geçerli sepetle ödeme tamamlanır", async () => {
  const cart = createCart();
  cart.add(product);
  const result = await checkout(cart, paymentMethod);
  expect(result.status).toBe("confirmed");
});
```

Özellikleri:

- Kullanıcının ya da çağıranın önemsediği davranışı sınar
- Yalnız açık arayüzü kullanır
- İç yeniden düzenlemeden sağ çıkar
- NASIL'ı değil NE'yi anlatır
- Test başına tek mantıksal doğrulama

## Kötü test

**İç ayrıntı testi:** iç yapıya bağlıdır.

```typescript
// KÖTÜ: uygulama ayrıntısını sınar
test("checkout paymentService.process'i çağırır", async () => {
  const mockPayment = jest.mock(paymentService);
  await checkout(cart, payment);
  expect(mockPayment.process).toHaveBeenCalledWith(cart.total);
});
```

Uyarı işaretleri:

- İç yardımcıyı taklit etmek
- Özel yöntemi sınamak
- Çağrı sayısını ya da sırasını doğrulamak
- Davranış değişmeden yeniden düzenlemede kırılmak
- Test adının NE yerine NASIL'ı anlatması
- Arayüz yerine dış yoldan doğrulamak

```typescript
// KÖTÜ: doğrulamak için arayüzü atlar
test("createUser veritabanına yazar", async () => {
  await createUser({ name: "Ayşe" });
  const row = await db.query("SELECT * FROM users WHERE name = ?", ["Ayşe"]);
  expect(row).toBeDefined();
});

// İYİ: arayüzden doğrular
test("createUser kullanıcıyı geri getirilebilir yapar", async () => {
  const user = await createUser({ name: "Ayşe" });
  const retrieved = await getUser(user.id);
  expect(retrieved.name).toBe("Ayşe");
});
```

**Totolojik test:** beklenen değer uygulamayı yineler, test yapısı gereği geçer.

```typescript
// KÖTÜ: beklenen değer kodun hesapladığı yoldan hesaplanıyor
test("calculateTotal satırları toplar", () => {
  const items = [{ price: 10 }, { price: 5 }];
  const expected = items.reduce((sum, i) => sum + i.price, 0);
  expect(calculateTotal(items)).toBe(expected);
});

// İYİ: beklenen değer bağımsız, bilinen bir sabit
test("calculateTotal satırları toplar", () => {
  expect(calculateTotal([{ price: 10 }, { price: 5 }])).toBe(15);
});
```
