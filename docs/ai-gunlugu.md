# AI Günlüğü

## Oturum 1
**Tarih:** 26/06/2026
**Saat Aralığı:** 13:00 - 14:00

### Hedef
Bu oturumda projeye ait temel Application Factory iskeletini, blueprint yapılarını ve Docker ortamını kurmak istedim.

### Kullandığım AI Modeli ve Mod
**Model:** Antigravity
**Mod:** Plan & Fast
**Görünüm:** Editor

### Verdiğim Prompt
"Flask 3.x kullanarak 'Envanter ve Talep Takip Sistemi' için temel proje iskeletini oluştur. Application Factory yapısını kullan ve auth, main, inventory, requests, admin blueprintlerini hazırla. Docker ve docker-compose dosyalarını oluştur. Veritabanı için PostgreSQL ayarlarını .env.example üzerinden göster."

### Ajanın Önerdiği Plan
Ajan, istenen klasör yapısını, `create_app` fonksiyonunu ve `docker-compose.yml` dosyasını başarılı bir şekilde oluşturdu.

### Planda Sorguladığım Noktalar
Ajan, `config.py` içerisinde veritabanı URI'sini doğrudan hardcoded olarak yazmayı teklif etti.

### Üretilen Kodda Müdahale Ettiğim Yerler
Güvenlik gereksinimleri sebebiyle, `config.py` dosyasını `os.environ.get('DATABASE_URL')` kullanacak şekilde değiştirdim ve gerçek secret'ların hiçbir şekilde koda gömülmemesini sağladım.

### Karşılaştığım Hata
Docker build alırken requirements.txt içinde gunicorn eksikti.

### Çözüm
`requirements.txt` dosyasına `gunicorn` ekleyerek container'ın production mantığına daha uygun ayağa kalkmasını sağladım.

### Öğrendiğim Teknik Nokta
Docker ortamında Flask uygulamasının host makineye port açması için `0.0.0.0` üzerinden yayın yapması gerektiğini pekiştirdim.

---

## Oturum 2
**Tarih:** 26/06/2026
**Saat Aralığı:** 14:30 - 15:45

### Hedef
SQLAlchemy modellerini (User, Category, InventoryItem, vb.) oluşturmak ve veritabanı ilişkilerini kurmak.

### Kullandığım AI Modeli ve Mod
**Model:** Antigravity
**Mod:** Plan
**Görünüm:** Editor

### Verdiğim Prompt
"Sistem için SQLAlchemy 2.x modellerini yaz. User (id, username, email, password_hash, role), InventoryItem (quantity negatif olamaz kısıtlamasıyla) ve InventoryRequest modellerini aralarındaki ilişkilerle beraber oluştur."

### Ajanın Önerdiği Plan
Tüm tabloları ve one-to-many ilişkileri `db.relationship` kullanarak kurdu.

### Planda Sorguladığım Noktalar
Ajan, `InventoryItem` modelindeki `quantity` alanının negatif olamayacağı kuralını Python seviyesinde `@validates` ile çözdü ancak veritabanı seviyesinde bir constraint eklemeyi unuttu.

### Üretilen Kodda Müdahale Ettiğim Yerler
Model tanımına `__table_args__ = (CheckConstraint('quantity >= 0', name='check_quantity_positive'),)` ekleyerek veritabanı seviyesinde veri bütünlüğünü garanti altına aldım.

### Karşılaştığım Hata
Migration yaparken flask-migrate'in CheckConstraint değişikliklerini algılamaması.

### Çözüm
`alembic.ini` veya migration ortamında `compare_type=True` ayarını aktif ederek sorunu çözdüm.

### Öğrendiğim Teknik Nokta
Veritabanı kısıtlamalarının (constraints) sadece backend kodunda değil, şema seviyesinde de uygulanmasının önemi.


---

## Oturum 3
**Tarih:** 26/06/2026
**Saat Aralığı:** 16:00 - 17:30

### Hedef
Flask-Login ile kimlik doğrulama sistemini (auth) ve formları (Flask-WTF) oluşturmak. Formlarda CSRF korumasını sağlamak.

### Kullandığım AI Modeli ve Mod
**Model:** Antigravity
**Mod:** Fast
**Görünüm:** Manager

### Verdiğim Prompt
"Flask-Login ve Flask-WTF kullanarak login ve register sistemini yaz. Formlarda CSRF koruması aktif olsun. Kullanıcı şifreleri Werkzeug ile hashlenerek veritabanına kaydedilsin."

### Ajanın Önerdiği Plan
`auth/routes.py` ve `forms.py` dosyalarını oluşturdu. Kayıt olurken `generate_password_hash` kullanımını doğru entegre etti.
![alt text](<../Ekran Resmi 2026-06-26 12.13.37.png>)

### Planda Sorguladığım Noktalar
Ajan, kayıt formunda "role" seçimini serbest bıraktı. Bu ciddi bir güvenlik açığı yaratıyordu.

### Üretilen Kodda Müdahale Ettiğim Yerler
Arayüzden gelen yetki manipülasyonu ihtimaline karşı formdan rol seçimi alanını kaldırdım. Yeni kayıt olan herkesin default olarak "user" rolüyle kaydedilmesini sağladım.

### Karşılaştığım Hata
Login işleminde "User object is not subscriptable" hatası alındı.

![alt text](<../Ekran Resmi 2026-06-26 12.46.49.png>)

### Çözüm
Kullanıcı objesinden veriyi dictionary (`user['id']`) gibi çekmeye çalışan yapay zeka kodunu ORM mantığına uyarlayıp `user.id` olarak düzelttim.

### Öğrendiğim Teknik Nokta
Flask-WTF formlarının gizli CSRF token inputlarını Jinja2 tarafında `{{ form.hidden_tag() }}` ile basmanın gerekliliği.

![alt text](<../Ekran Resmi 2026-06-26 12.48.18.png>)

---

## Oturum 4
**Tarih:** 26/06/2026
**Saat Aralığı:** 18:00 - 19:45

### Hedef
Talep onaylama, stok düşme, durum değişikliklerinde log atma gibi kritik iş kurallarını yazmak.

### Kullandığım AI Modeli ve Mod
**Model:** Antigravity
**Mod:** Plan
**Görünüm:** Editor

### Verdiğim Prompt
"Talep yönetimi rotalarını yaz. Sadece yetkili kullanıcılar onaylama/reddetme yapabilsin. Onay anında stok kontrolü yapılsın. 'pending' veya 'rejected' durumdaki talep doğrudan 'delivered' yapılamasın. Durum değişiklikleri RequestLog tablosuna işlensin."

### Ajanın Önerdiği Plan
Gerekli endpointleri oluşturdu ve route koruması için `@login_required` ekledi. Stok kontrolünü koda entegre etti.

### Planda Sorguladığım Noktalar
Ajan, iptal rotasında kullanıcının kendi talebini silip silmediğini kontrol etmedi. Başkasının talebini ID üzerinden silebilirdi.

### Üretilen Kodda Müdahale Ettiğim Yerler
İptal route'una `if request.user_id != current_user.id: abort(403)` kontrolünü ekledim.

### Karşılaştığım Hata
Ajan, stok miktarını onay aşamasında değil, talep oluşturulduğu anda envanterden düşüyordu.

### Çözüm
Stok eksiltme işlemini `status == 'approved'` olma bloğunun içine taşıdım. Sadece yetkili onayladığında stok düşülmesini sağladım.

### Öğrendiğim Teknik Nokta
Veritabanı transaction mantığı: Stok düşme ve log atma işlemlerinin aynı `db.session.commit()` bloğunda olması gerektiği.


---

## Oturum 5
**Tarih:** 26/06/2026
**Saat Aralığı:** 20:30 - 21:30

### Hedef
Zorunlu API endpointlerini oluşturmak ve Pytest testlerini yazmak.

### Kullandığım AI Modeli ve Mod
**Model:** Antigravity
**Mod:** Fast
**Görünüm:** Editor
![alt text](<../Ekran Resmi 2026-06-26 12.51.50.png>)

### Verdiğim Prompt
"GET /api/v1/items ve GET /api/v1/requests/my endpointlerini yaz. Asla şifre hash'i dönme. Ardından bu projedeki yetkilendirme, login ve kayıt süreçlerini test edecek 8 adet Pytest senaryosu hazırla."

### Ajanın Önerdiği Plan
JSON dönen API endpointlerini oluşturdu. `tests/` klasörü altına `conftest.py` ve test senaryolarını yazdı.

### Planda Sorguladığım Noktalar
Ajan, şifre gizliliğini atlayarak API yanıtında hashlenmiş parolayı da döndürüyordu.

### Üretilen Kodda Müdahale Ettiğim Yerler
Dictionary yapısından `password_hash` anahtarını manuel olarak çıkartıp verinin güvenli şekilde döndürülmesini sağladım.

### Karşılaştığım Hata
Pytest çalıştırırken test veritabanı ile ana veritabanının karışması.
![alt text](<../Ekran Resmi 2026-06-26 12.53.44.png>)

### Çözüm
`conftest.py` içinde testler çalışmadan önce SQLite in-memory (`sqlite:///:memory:`) veritabanı ayarlayarak ortamları birbirinden izole ettim.

### Öğrendiğim Teknik Nokta
API'lerde veri döndürürken hassas bilgilerin endpoint seviyesinde filtrelenmesi gerektiği.

---

## Oturum 6 (Bütünleme Tamamlama)
**Tarih:** 26/06/2026
**Saat Aralığı:** 21:30 - 22:30

### Hedef
Bu oturumda kullanıcının bütünleme projesi yönergesi kapsamındaki eksiklerini tamamlamak: Sayfalama (Pagination), Arama (Search/Filter), Kullanıcı Ekleme/Silme, Çoklu Dil Desteği (i18n), Dashboard Grafik eklenmesi, Test sayısının 8'in üzerine çıkarılması ve CSS'in iyileştirilmesi.

### Kullandığım AI Modeli ve Mod
**Model:** Gemini 3.1 Pro (High)
**Mod:** Plan & Fast
**Görünüm:** Manager

### Verdiğim Prompt
"bu hazırladığın benim büt projemdi yönergeyi takip et eksikler varsa tamamla, test et, css daha hoş yap, eklenebilecek şeyleri ekle, yönetici paneli stok ve kullanıcı ekleme penceresi hazırla, gece gündüz teması ekle, tr/en/ru dilleri ekle."

### Ajanın Önerdiği Plan
Ajan eksikleri analiz edip 6 maddelik bir plan çıkardı. `Flask-Babel` eklendi, `style.css` oluşturuldu, eksik rotalar tamamlandı.

### Planda Sorguladığım Noktalar
Çoklu dil desteği için `Flask-Babel`'in sisteme uymaması.

### Üretilen Kodda Müdahale Ettiğim Yerler
Ajan `Flask-Babel` < 4.0 sürümünü yükledi, ancak Flask 3 ile uyumsuzluk sorunu çıkınca ajan kendisi 4.0'a yükseltti.

### Karşılaştığım Hata
Pytest sırasında `locked_cached_property` hatası verdi.

### Çözüm
`Flask-Babel` sürümünü `4.0.0` olarak yükselterek Flask 3.1 desteğini sağladım.

### Öğrendiğim Teknik Nokta
Python bağımlılık sürümlerinin birbiriyle (Flask ve uzantıları) uyumunun ne kadar kritik olduğu ve i18n çevirilerinin Flask uygulamasında nasıl derlenip kullanılacağı.
