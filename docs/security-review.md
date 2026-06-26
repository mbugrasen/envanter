# Güvenlik Raporu

## Kontrol: Şifre güvenliği
**Durum:** Başarılı
**İlgili Dosyalar:** `app/auth/routes.py`, `app/models/user.py`
**Açıklama:** Kullanıcı şifreleri veritabanında hiçbir zaman düz metin (plaintext) olarak saklanmamaktadır. `werkzeug.security.generate_password_hash` kullanılarak, modern kriptografik standartlara uygun (`scrypt`) hashleme yöntemiyle korunmaktadır. Oturum açarken de şifre karşılaştırması hash üzerinden `check_password_hash` metodu ile güvenli bir şekilde yapılmaktadır.

## Kontrol: CSRF
**Durum:** Başarılı
**İlgili Dosyalar:** `app/__init__.py`, `app/templates/base.html`, `tests/test_api_and_business.py`
**Açıklama:** Sisteme `Flask-WTF` eklentisi entegre edilmiştir ve Application Factory yapılandırmasında CSRF koruması global olarak aktifleştirilmiştir (`WTF_CSRF_ENABLED=True`). Geliştirilen tüm POST istekleri taşıyan formlarda `{{ form.hidden_tag() }}` kullanılarak Cross-Site Request Forgery (CSRF) saldırılarına karşı tam koruma sağlanmıştır.

## Kontrol: Yetki kontrolü
**Durum:** Başarılı
**İlgili Dosyalar:** `app/utils/decorators.py`, `app/requests/routes.py`, `app/admin/routes.py`
**Açıklama:** Role-Based Access Control (RBAC) standartları doğrultusunda özel bir `@role_required` decorator'ü yazılmıştır. Yalnızca yetkililerin ("admin" veya "inventory_manager") erişmesi gereken talep onaylama, iptal etme veya admin paneline erişim gibi endpoint'lerde oturum kontrolü yapılmakta ve yetkisiz kişilerin erişim denemeleri 403 Forbidden HTTP kodu ile sunucu seviyesinde tamamen engellenmektedir.

## Kontrol: SQL Injection
**Durum:** Başarılı
**İlgili Dosyalar:** `app/requests/routes.py`, `app/auth/routes.py`, `app/models/*`
**Açıklama:** Uygulama, raw SQL sorguları kullanmak yerine tam kapsamlı SQLAlchemy ORM yapısını kullanmaktadır. Parametrelendirilmiş sorgular (`User.query.filter_by`, `db.session.get()`) sayesinde, kullanıcı tarafından dışarıdan gönderilen zararlı SQL komutları otomatik olarak temizlenmekte (escape işlemi) ve veritabanına enjeksiyon yapılması imkansız hale getirilmektedir.

## Kontrol: env güvenliği
**Durum:** Başarılı
**İlgili Dosyalar:** `config.py`, `.env.example`, `docker-compose.yml`
**Açıklama:** Veritabanı bağlantı adresleri, sunucu portları ve gizli anahtarlar gibi kritik ortam değişkenleri kaynak kod (source code) içerisine gömülmemiş; projenin kök dizinindeki `.env` dosyasından okunacak şekilde (`os.environ.get`) dinamikleştirilmiştir. Git deposuna asıl şifreleri barındırmayan sadece şablon olan `.env.example` dosyası gönderilerek bilgi sızıntısı önlenmiştir.

## Kontrol: SECRET_KEY
**Durum:** Başarılı
**İlgili Dosyalar:** `config.py`
**Açıklama:** Flask uygulamasının session (oturum) yönetimi ve CSRF token üretiminde kullandığı kriptografik anahtar olan `SECRET_KEY`, güvenli bir şekilde environment variable üzerinden alınmaktadır. Geliştirme (development) ortamında bir varsayılan değer tanımlı olsa da, production ortamına geçildiğinde uygulamanın dışarıdan güçlü bir secret key ile beslenmesi mecburi tutulmuştur.

## Kontrol: API güvenliği
**Durum:** Başarılı
**İlgili Dosyalar:** `app/api/routes.py`, `tests/test_api_and_business.py`
**Açıklama:** Geliştirilen JSON API endpoint'lerinde, yetkilendirmesi gereken özel veriler (`/api/v1/requests/my`) için `@login_required` kullanılarak oturum zorunluluğu getirilmiştir. En kritik güvenlik önlemi olarak, veritabanından sorgulanan kullanıcı nesneleri (objects) API yanıtına (response) dönüştürülürken Manuel Whitelisting tekniği uygulanmış; `password_hash` ve diğer sistem ayarları kasıtlı olarak veriden ayrıştırılarak dış dünyaya kesinlikle sızdırılmamıştır. Bu durum Pytest senaryolarında da kanıtlanmıştır.
