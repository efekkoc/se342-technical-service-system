# Türkçe Konuşmacı Notları — SE 342 Vize Sunumu (6–7 Dakika)

**Sunan:** Turgut Efekan Koç (220706050)  
**Proje:** Technical Service & Repair Tracking System (`TSTS`)  

---

## Slide 1 — Proje Akışı ve Gereksinimler (~1 dk)
> "Merhaba, ben Turgut Efekan Koç. Bugün SE 342 vize projem olan Teknik Servis ve Tamir Takip Sistemi'ni sunacağım.
>
> Önce temel iş akışından başlayalım. Müşteri arızalı cihazı için bir servis talebi açtığında kayıt `OPEN` durumunda başlar. Servis görevlisi talebi aktif bir teknisyene atadığında durum `ASSIGNED` olur. Teknisyen cihazı inceleyip fiyat teklifi hazırladığında talep `QUOTED` durumuna geçer. Burada kritik karar noktası var: Müşteri teklifi onaylarsa onarım başlar (`IN_REPAIR`) ve bitince cihaz müşteriye teslim edilir (`DELIVERED`). Müşteri teklifi reddederse onarım başlamaz ve talep doğrudan `CLOSED_REJECTED` olarak kapanır.
>
> Bu akışı kapsamak için 8 işlevsel gereksinim (`FR-01..FR-08`) ve 3 ölçülebilir işlevsel olmayan gereksinim (`NFR-01..NFR-03`) belirledim: kısıtların %100 uygulanması, indekslerle 100 ms altında sorgu yanıtı ve ISO-8601 tarih tutarlılığı. Arayüz ve dinamik testler final kapsamında bırakıldı."

---

## Slide 2 — Jira Proje Planı (`TSTS`) (~1 dk)
> "İkinci slaytta `TSTS` Jira proje planı yer alıyor. Çalışmayı 5 Sprint ve 5 Epik altında topladım: Gereksinim Analizi, UML Modelleme, Veritabanı Tasarımı ve SQL, Statik Test ve Sunum/Teslim.
>
> Her Epik altında dengeli şekilde 2 Story ve 4 Task bulunuyor; toplam 35 aktif kayıt var. Hepsinde sorumlu, bitiş tarihi (9 Aralık) ve `FR`/`NFR` bağlantıları tanımlı. Öncelikleri de hepsini High yapmak yerine Highest, High, Medium, Low ve Lowest arasında gerçekçi şekilde dağıttım. SVG diyagramlarımızı ve sunum dosyalarını da ilgili Jira görevlerine doğrudan ekledim ve tüm kayıtları Done durumuna getirdim."

---

## Slide 3 — Önemli Tasarım Kararı: UML ve ERD (~1.5 dk)
> "Üçüncü slaytta UML ve ERD tarafındaki önemli tasarım kararlarını görebilirsiniz.
>
> Use Case diyagramında çöp adam aktörleri sistem sınırının dışında tuttum, ovallerin içinde ise küçük arayüz adımları yerine doğrudan üst düzey kullanıcı hedeflerini gösterdim. Sequence diyagramında en önemli kısım müşterinin teklif kararı için kurduğum `alt` bloğu: onay yolunu (`APPROVED` $\rightarrow$ `IN_REPAIR`) ve ret yolunu (`REJECTED` $\rightarrow$ `CLOSED_REJECTED`) veritabanı doğrulama adımıyla birlikte net biçimde ayırdım.
>
> Veritabanı tarafında ise `FR-04` iş kuralını — yani teklif onaylanmadan onarımın başlayamamasını — yalnızca uygulama koduna bırakmayıp doğrudan SQLite içinde zorunlu kıldım. `service_quotes.request_id` üzerindeki `UNIQUE` kısıtı talep başına en fazla bir teklif olmasını sağlıyor, `technician_id` yalnızca `OPEN` durumundayken `0..1` (isteğe bağlı) tanımlandı ve `trg_prevent_repair_without_approved_quote` tetikleyicisi `APPROVED` teklif yoksa `IN_REPAIR` geçişini engelliyor."

---

## Slide 4 — Çalışan SQLite Veritabanı ve Sorgu Çıktıları (~1.5 dk)
> "Dördüncü slaytta `schema.sql`, `seed.sql` ve `queries.sql` dosyalarının boş bir SQLite 3 veritabanında (`PRAGMA foreign_keys = ON`) çalıştırılmış çıktılarını görüyoruz.
>
> README'de açık talep sayılan durumları `OPEN`, `ASSIGNED`, `QUOTED`, `IN_REPAIR` ve `REPAIR_COMPLETED` olarak tanımladım; `DELIVERED` ve `CLOSED_REJECTED` kapalı sayılıyor.
>
> Birinci sorgu (`FR-07`), Teknisyen 1 Ahmet Yılmaz'a atanmış açık talepleri listeliyor: talep 2 (`ASSIGNED`), talep 3 (`QUOTED`) ve talep 4 (`IN_REPAIR`) dönüyor; talep 6 ise `DELIVERED` olduğu için hariç tutuluyor.
>
> İkinci sorgu (`FR-08`), müşteri kararı bekleyen (`PENDING_APPROVAL`) teklifleri getiriyor: Ceren Yıldız'ın MacBook Air M2 cihazı için 4250.0 tutarlı Teklif 1 ve Burak Şahin'in Galaxy Tab S9 cihazı için 3600.0 tutarlı Teklif 2 listeleniyor."

---

## Slide 5 — Statik İnceleme Bulgusu ve LLM Doğrulaması (~1–1.5 dk)
> "Son olarak statik test bölümünde dört inceleme yöntemini (Informal Review, Walkthrough, Technical Review ve Inspection) açıkladım ve gereksinimler, ERD ile `schema.sql` üzerinde resmi Inspection uyguladım.
>
> İki bulgu kaydedip ikisini de düzelttim. Birincisi, ilk şemada onaylı teklif olmadan `IN_REPAIR` durumuna geçişi engelleyen bir DB kuralı yoktu; `FR-04` tetikleyicisini ekleyip `request_id = 3` üzerinde test ederek hatayı yakaladığını doğruladım. İkincisi, ilk ERD'de teknisyen ilişkisi `0..1` yerine zorunlu `1` çizilmişti ve `schema.sql`'de `technician_id` ile `delivered_at` için duruma bağlı `CHECK` kısıtları eksikti; ikisini de düzelttim.
>
> LLM çıktılarının doğrulanması konusunda ise çıktıları tek tek kontrol ettim: Jira'da Türkçe kayıt türlerini doğrulayıp 5 Epik ve öncelikleri dengeledim, `erd-diagram.svg` içindeki XML `--` yorum hatasını bulup düzelttim ve tüm SQL dosyalarını `sqlite3` üzerinde sıfırdan çalıştırıp sorgu çıktılarını ve tetikleyiciyi bizzat test ettim. Dinlediğiniz için teşekkürler, sorularınızı alabilirim."
