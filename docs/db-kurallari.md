# Veritabanı Kuralları

Bu kurallar ilk Alembic migration'ından önce ekipçe kabul edilir. Sonradan değiştirmek zordur.

## 1. naming_convention (kısıt ve indeks adları)

Birincil anahtar, yabancı anahtar, benzersizlik ve indeks adları otomatik ve tutarlı üretilir.
Böylece migration'lar farklı bilgisayarlarda aynı adları üretir ve karışmaz.

- Birincil anahtar: `pk_<tablo>`
- Yabancı anahtar: `fk_<tablo>_<sütun>_<hedef_tablo>`
- Benzersiz: `uq_<tablo>_<sütun>`
- İndeks: `ix_<tablo>_<sütun>`

`SQLModel.metadata.naming_convention` ile ilk migration'dan önce tanımlanır.

## 2. timestamptz (saat dilimli tarih)

- Bütün tarih-saat sütunları `timestamptz` olarak saklanır.
- Veritabanı ve sunucu UTC ile çalışır (`TimeZone=UTC`).
- Günlük seri ve haftalık sıralama gibi "gün/hafta" hesapları uygulama katmanında
  `Europe/Istanbul` saatine göre yapılır. Hafta Pazartesi 00:00'da başlar.

## 3. Kimlikler: UUIDv7 ve sabit içerik kimliği

- Kullanıcı, oturum, deneme gibi kayıtların kimliği UUIDv7'dir (Python 3.14'te `uuid.uuid7()`).
  UUIDv7 zamana göre sıralıdır, bu yüzden indekslerde daha verimlidir.
- İçerik kimlikleri (kurs, ünite, ders, soru) sabit metindir, örn. `py-u1-l2-q3`.
  Bu kimlikler bir kez verilir ve sonra değiştirilmez; kullanıcı ilerlemesi bunlara bağlıdır.

## 4. snake_case ve tekil tablo adları

- Tablo ve sütun adları küçük harf ve alt çizgiyle yazılır: `app_user`, `total_xp`.
- Tablo adları tekildir: `lesson`, `question` (`lessons` değil).
- Kodda (sınıf adları) PascalCase kullanılır: `AppUser`.

## Ek kurallar

- Bir PR = bir migration. Birleşmiş bir migration dosyası değiştirilmez, yenisi yazılır.
- İçerik tabloları kullanıcı verisinden `ON DELETE RESTRICT` ile korunur; kullanıcı verisi
  hesap silinirken `CASCADE` ile temizlenir.
- İçerik fiziksel silinmez, `status = 'retired'` yapılır. Geçerli değerler: `active`, `retired`
  (`CHECK` kısıtıyla sınırlanır).
- XP verirken `xp_event` kaydı ve `app_user.total_xp` güncellemesi **aynı transaction** içinde yapılır.
- Her `CHECK` ve benzersizlik kuralı uygulama koduna güvenmek yerine veritabanına yazılır
  (ayrıntılar `erd.md` içinde).
- `naming_convention` ilk model sınıfı yazılmadan önce tanımlanır; böylece tablolar baştan
  bu kurala göre oluşur.
