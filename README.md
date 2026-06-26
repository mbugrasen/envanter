# Envanter ve Talep Takip Sistemi

## Projenin Demo Videosu
https://drive.google.com/file/d/1fQrh-2Rdh3arJJDkXa0nf6-aO4qizbEK/view?usp=drive_link

## Projenin Amacı
Bu proje, şirket içi bir "Envanter ve Talep Takip Sistemi" oluşturmayı hedeflemektedir. Çalışanların kurum içindeki donanım veya sarf malzemesi ihtiyaçlarını sistem üzerinden talep edebilmesi, bu taleplerin yetkililer tarafından stok kontrolüne tabi tutularak onaylanıp veya reddedilerek yönetilmesi ve her bir işlemin detaylı tarihçesiyle kayıt altına alınması sağlanmaktadır. Süreç, şeffaflığı ve operasyonel verimliliği artırmak üzere tasarlanmıştır.

## Kullanılan Teknolojiler
- **Web Framework:** Flask 3.x
- **Veritabanı ORM:** SQLAlchemy 2.x (Flask-SQLAlchemy)
- **Veritabanı Migration:** Flask-Migrate (Alembic)
- **Kimlik Doğrulama:** Flask-Login
- **Formlar ve Validasyon:** Flask-WTF (WTForms)
- **Veritabanı:** PostgreSQL (Docker ortamında) / SQLite (Test ortamında)
- **Konteynerleştirme:** Docker & Docker Compose
- **Test:** Pytest, pytest-flask
- **Arayüz:** HTML5, Bootstrap 5, Jinja2

## Roller ve Yetkiler
Sistem üç ana rolden oluşmaktadır:
1. **User (Normal Kullanıcı):** Yalnızca talep oluşturabilir, kendi taleplerinin durumunu görüntüleyebilir ve sadece `pending` durumunda olan kendi taleplerini iptal edebilir.
2. **Inventory Manager (Envanter Yöneticisi):** Envanter üzerindeki stokları görüntüleyebilir, kullanıcıların taleplerini değerlendirebilir (onaylama, reddetme, teslim etme). Sistem ayarlarına veya diğer yöneticilerin yetkilerine müdahale edemez.
3. **Admin (Sistem Yöneticisi):** Sistemin tam yetkili yöneticisidir. Tüm yönetici işlevlerine erişimin yanı sıra sistem seviyesindeki ayar ve değişikliklere (ileride genişletilmek üzere admin panelinden) erişme yetkisine sahiptir.

## Veritabanı Modelleri
Projede kullanılan veri tabloları ve birbirleriyle olan ilişkileri:
- **User:** Kullanıcı kimlik bilgileri, şifre hashleri ve roller (Enum: user, inventory_manager, admin). *Department ile Many-to-One ilişkisi.*
- **Department:** Kurum içi departmanlar. *User ile One-to-Many ilişkisi.*
- **Category:** Envanter öğelerinin kategorileri. *InventoryItem ile One-to-Many ilişkisi.*
- **InventoryItem:** Sistemde takip edilen malzemeler. Stok miktarı negatif olamaz kısıtlamasına (`CheckConstraint`) sahiptir. *InventoryRequest ile One-to-Many ilişkisi.*
- **InventoryRequest:** Kullanıcıların malzeme talepleri. *User ve InventoryItem ile Many-to-One, RequestLog ile One-to-Many ilişkisi.*
- **RequestLog:** Talep durum geçişlerinin (örn. pending -> approved) detaylı log kayıtları. *InventoryRequest ile Many-to-One ilişkisi.*

## Kurulum
Bilgisayarınızda Python 3.10+ kurulu olması gerekmektedir. Projeyi lokalde çalıştırmak için:

1. Bağımlılıkları yükleyin:
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # Windows için: venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. `.env` dosyasını oluşturun (Aşağıdaki .env Ayarları başlığına bakınız).

## .env Ayarları
Sistemin çalışabilmesi için ana dizinde bir `.env` dosyası bulunmalıdır. Örnek `.env` içeriği (.env.example dosyasından kopyalanabilir):

```env
FLASK_APP=run.py
FLASK_DEBUG=1
SECRET_KEY=sizin_super_gizli_anahtariniz_buraya
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/inventory_db
```

## Migration Komutları
Veritabanı modellerinde yapılan değişiklikleri uygulamak veya ilk kurulumu gerçekleştirmek için:
```bash
flask db init      # Yalnızca ilk kurulumda
flask db migrate -m "migration mesaji"  # Yeni model veya alan eklendiğinde
flask db upgrade   # Veritabanını güncellemek için
```

## Uygulamayı Çalıştırma
Sistemi lokal test sunucusuyla ayağa kaldırmak için:
```bash
flask run
```
Veya `run.py` dosyası üzerinden:
```bash
python3 run.py
```

Uygulama varsayılan olarak `http://127.0.0.1:5000` adresinde çalışacaktır.

## Docker ile Çalıştırma
Sistemi, PostgreSQL veritabanı ile birlikte tamamen izole bir konteyner ortamında başlatmak için:
```bash
docker-compose up -d --build
```
Konteynerleri durdurmak için:
```bash
docker-compose down
```

## Testleri Çalıştırma
İş kurallarını ve API endpointlerini doğrulayan otomatize testleri çalıştırmak için:
```bash
pytest tests/ -v
```

## API Endpointleri
JSON formatında yanıt dönen uç noktalar:
- **`GET /api/v1/items`**: Tüm envanter ürünlerini ve stok kritik seviyesi bilgisini (`status: normal/critical`) döner.
- **`GET /api/v1/requests/my`**: (Giriş gerektirir) Kullanıcının kendi talep geçmişini ve logları döner. Şifre vb. gizli bilgiler filtrelenir.

## Demo Videosu
Projenin uçtan uca kullanım senaryosunu içeren tanıtım videosunu klasör içinde bulabilirsiniz. [demo-linki_buraya_eklenebilir]

## AI Kullanım Süreci
Sistem, planlama, kod iskeleti oluşturma ve test geliştirme aşamalarında Google DeepMind Antigravity AI asistanı kullanılarak eşli programlama (pair-programming) mantığıyla geliştirilmiştir. Detaylı geliştirme adımları ve ajanın aldığı roller `docs/ai-gunlugu.md` içerisinde yer almaktadır.
