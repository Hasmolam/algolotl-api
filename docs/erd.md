# ERD v1 (taslak)

Kaynaklar: API sözleşmesi, mobil ekranlar ve haftalık plan. Sütun listeleri taslaktır;
`content.schema.json` ve Ada ile yapılacak alan doğrulamasından sonra güncellenir.

Okuma kılavuzu: `||--o{` "bir tanesine karşı çok" demektir (bir kullanıcının çok denemesi var).
`PK` birincil anahtar, `FK` yabancı anahtar, `UK` benzersiz demektir.

```mermaid
erDiagram
    APP_USER ||--o{ AUTH_SESSION : sahip
    AUTH_SESSION ||--o{ REFRESH_TOKEN : sahip
    APP_USER ||--o{ EMAIL_TOKEN : sahip
    COURSE ||--o{ UNIT : icerir
    UNIT ||--o{ LESSON : icerir
    LESSON ||--o{ QUESTION : icerir
    CONTENT_RELEASE ||--o{ LESSON_ATTEMPT : surum
    APP_USER ||--o{ LESSON_ATTEMPT : yapar
    LESSON ||--o{ LESSON_ATTEMPT : hakkinda
    LESSON_ATTEMPT ||--o{ QUESTION_ANSWER : icerir
    QUESTION ||--o{ QUESTION_ANSWER : hakkinda
    APP_USER ||--o{ LESSON_PROGRESS : ilerleme
    LESSON ||--o{ LESSON_PROGRESS : hakkinda
    APP_USER ||--o{ XP_EVENT : kazanir
    APP_USER ||--o{ DAILY_ACTIVITY : yapar
    APP_USER ||--o| USER_STREAK : sahip

    APP_USER {
        uuid id PK
        text email UK
        text display_name
        text password_hash
        text timezone
        int total_xp
        int failed_login_count
        timestamptz locked_until
        timestamptz created_at
    }
    AUTH_SESSION {
        uuid id PK
        uuid user_id FK
        timestamptz created_at
        timestamptz revoked_at
    }
    REFRESH_TOKEN {
        uuid id PK
        uuid session_id FK
        text token_hash UK
        uuid parent_id FK
        uuid replaced_by_id FK
        timestamptz expires_at
        timestamptz used_at
    }
    EMAIL_TOKEN {
        uuid id PK
        uuid user_id FK
        text purpose
        text token_hash UK
        timestamptz expires_at
        timestamptz used_at
    }
    COURSE {
        text id PK
        text title
        text syntax_language
        text status
    }
    UNIT {
        text id PK
        text course_id FK
        text title
        int position
        text status
    }
    LESSON {
        text id PK
        text unit_id FK
        text title
        int position
        text status
        text content_hash
    }
    QUESTION {
        text id PK
        text lesson_id FK
        text type
        int position
        jsonb payload
        jsonb answer
        text status
        text content_hash
    }
    CONTENT_RELEASE {
        uuid id PK
        text git_sha UK
        timestamptz imported_at
    }
    LESSON_ATTEMPT {
        uuid id PK
        uuid user_id FK
        text lesson_id FK
        uuid content_release_id FK
        timestamptz started_at
        timestamptz completed_at
        timestamptz received_at
        int correct_count
        int total_count
        int xp_awarded
    }
    QUESTION_ANSWER {
        uuid id PK
        uuid attempt_id FK
        text question_id FK
        jsonb submitted
        boolean is_correct
    }
    LESSON_PROGRESS {
        uuid user_id PK
        text lesson_id PK
        timestamptz completed_at
    }
    XP_EVENT {
        uuid id PK
        uuid user_id FK
        int amount
        text source_type
        text source_id
        timestamptz created_at
    }
    DAILY_ACTIVITY {
        uuid user_id PK
        date local_date PK
    }
    USER_STREAK {
        uuid user_id PK
        int current_streak
        int longest_streak
        date last_active_date
    }
```

## Önemli kısıtlar

- `app_user.email`: normalize edilmiş (küçük harf) hâliyle benzersiz.
- `refresh_token.token_hash`: düz metin değil SHA-256 hash'i, benzersiz.
- `lesson_progress`: birincil anahtar (`user_id`, `lesson_id`); aynı çift için ikinci satır olamaz.
- `xp_event`: (`user_id`, `source_type`, `source_id`) benzersiz; çift XP yazılamaz.
- `daily_activity`: birincil anahtar (`user_id`, `local_date`).
- İçerik tablolarına giden yabancı anahtarlar `ON DELETE RESTRICT`.
- `question_answer`: (`attempt_id`, `question_id`) benzersiz; bir denemede aynı soruya ikinci cevap yazılamaz.
- `xp_event.source_id` `NOT NULL`. (PostgreSQL'de benzersizlik kısıtı NULL değerleri aynı saymaz, `NULL` olursa çift XP engellenemez.)
- `user_streak`: bir kullanıcının sıfır veya bir kaydı olur; ilk aktivitede oluşturulur (şemadaki `||--o|`).
- `status` sütunları (`course`, `unit`, `lesson`, `question`): `CHECK (status IN ('active', 'retired'))`.

## CHECK kısıtları

| Tablo | Kısıt |
|---|---|
| `app_user` | `total_xp >= 0` |
| `lesson_attempt` | `correct_count <= total_count` |
| `lesson_attempt` | `completed_at >= started_at` |
| `user_streak` | `current_streak >= 0` |
| `user_streak` | `longest_streak >= current_streak` |

## Haftalık sıralama

Haftalık XP ayrı bir tabloda tutulmaz; `xp_event` kayıtlarından toplanır. Hafta
Pazartesi 00:00 `Europe/Istanbul` saatinde başlar. Sorgu için `xp_event (created_at)`
üzerinde indeks düşünülür; ihtiyaç ölçülünce eklenir.

## Ekipçe karara bağlanacaklar (ilk migration'dan önce)

- [ ] **İçerik sürümleri:** MVP'de sürüm tablosu yok; her denemenin sonucu (`is_correct`, `xp_awarded`)
      deneme anında kaydedilir, sonradan içerik düzeltilse de geçmiş sonuç değişmez.
      `content_release` hangi içerik sürümüyle yapıldığını izler. Eski soru metinlerinin tam
      arşivi MVP sonrasına bırakılır. Onaylıyor muyuz?
- [ ] **Sıralama benzersizliği:** `(course_id, position)`, `(unit_id, position)`, `(lesson_id, position)`
      için veritabanı kısıtı mı, yoksa içerik aktarma komutunda doğrulama mı? Veritabanı
      kısıtı koyarsak `retired` kayıtların sırasını boşaltmak veya kısmi benzersiz indeks
      (`WHERE status = 'active'`) gerekir.
- [ ] **XP tutarlılığı:** `xp_event` kaydı ve `app_user.total_xp` güncellemesi tek transaction içinde
      yapılır.
