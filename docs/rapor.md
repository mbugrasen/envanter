# Envanter ve Talep Takip Sistemi Teknik Raporu

## 1. Projenin Amacı ve Kapsamı
Geliştirilen "Envanter ve Talep Takip Sistemi", organizasyon içerisindeki sarf malzemeleri, demirbaşlar ve benzeri şirket kaynaklarının tahsis işlemlerini standardize etmeyi amaçlayan bir web tabanlı otomasyon projesidir. Kurumlarda donanım ve malzeme taleplerinin e-posta ya da kağıt formlarla yapılması; takip zorluklarına, stoklarda uyumsuzluklara ve şeffaflık eksikliklerine yol açmaktadır. Bu proje, bu süreçleri uçtan uca dijitalleştiren güvenli ve modern bir platform sunar.

Uygulama, temel olarak çalışanların ihtiyaç duydukları envanter kalemlerini sistem üzerinden talep etmelerini ve departman amirleri ile sistem yöneticilerinin bu talepleri merkezi bir panel üzerinden yönetmelerini sağlar. Bu kapsamda, uygulamanın teknik altyapısı Python Flask web framework'ü etrafında inşa edilmiş; veritabanı yönetimi için SQLAlchemy ORM, güvenli yetkilendirme için Flask-Login ve yapılandırılmış form doğrulamaları için Flask-WTF kullanılmıştır. Veritabanı altyapısında üretim (production) ortamları için PostgreSQL tercih edilirken, izole edilmiş test otomasyonları in-memory SQLite üzerinden yürütülmektedir. Proje aynı zamanda Docker konteynerizasyon yaklaşımı kullanılarak platform bağımsız ve taşınabilir bir mimariye oturtulmuştur.

## 2. Kullanıcı Rolleri ve Yetki Mantığı
Sistemde güvenlik ve yetkilendirme mimarisi, Role-Based Access Control (RBAC) standartlarına uygun olarak inşa edilmiştir. Kullanıcı tablosundaki `role` alanı, SQLAlchemy içerisinde bir Enum (numaralandırma) yapısıyla tanımlanmış olup, "user", "inventory_manager" ve "admin" olmak üzere üç temel rol seviyesi mevcuttur.

- **User (Kullanıcı):** Sistemdeki en düşük yetki seviyesidir. Bir "user", yalnızca envanteri listeleyebilir, ihtiyacı doğrultusunda sistem üzerinden yeni talep oluşturabilir, kendi taleplerinin güncel durumlarını takip edebilir ve yalnızca `pending` (beklemede) statüsünde olan taleplerini iptal edebilir. Diğer kullanıcıların taleplerine erişimi backend tarafından sıkı kontrollerle (`current_user.id` doğrulaması) engellenmiştir.
- **Inventory Manager (Envanter Yöneticisi):** Talep yönetim sürecindeki asıl karar vericidir. Bekleyen tüm talepleri filtreleyip görüntüleyebilir. Yeterli stok bulunması koşuluyla taleplere onay (`approved`) verebilir veya gerekçe (yönetici notu) belirterek talepleri reddedebilir (`rejected`). Onaylanmış taleplerin teslimatını gerçekleştirerek süreci tamamlar. Yönetici, diğer yöneticilerin ayarlarında veya departman/kategori ekleme gibi sistem düzeyindeki değişikliklerde yetki sahibi değildir.
- **Admin (Sistem Yöneticisi):** Sistemin en yetkili hesabı olup, "Inventory Manager" yetkilerinin tamamına ek olarak, sistem mimarisine ait temel verileri (Kullanıcı yönetimi, departman oluşturma, kategori tanımlama) düzenleme yetkisine sahip olması planlanmıştır.

Yazılımsal açıdan bu yetki yönetimi, `app/utils/decorators.py` modülü içinde tanımlanan `@role_required` decorator'ü ile çözülmüştür. Bu özel fonksiyon, argüman olarak kabul edilen rolleri, aktif oturumdaki kullanıcının yetkisiyle kontrol eder. Eğer uyumsuzluk varsa, kod bloğu hiç çalışmadan Flask üzerinden doğrudan 403 Forbidden HTTP durum kodu döner.

## 3. Veritabanı Modelleri ve İlişkiler
Uygulamanın veri katmanı (Data Layer), nesne ilişkisel eşleme (ORM) standartlarına uygun olarak SQLAlchemy 2.x Mapped/mapped_column yapısıyla modellenmiştir. Tablolar arasındaki ana ilişkiler şu şekilde kurgulanmıştır:

- **Department -> User (One-to-Many):** Her departman, bünyesinde birden fazla çalışana sahip olabilir, ancak her bir kullanıcının yalnızca tek bir departmanı vardır.
- **Category -> InventoryItem (One-to-Many):** Her envanter kalemi ("Laptop", "Kalem", "Monitor") tek bir üst kategori altında toplanır.
- **User -> InventoryRequest (One-to-Many):** Kullanıcıların çok sayıda talebi olabilir. `user_id` üzerinden ilgili kullanıcının referansı saklanır.
- **InventoryItem -> InventoryRequest (One-to-Many):** Her bir envanter malzemesi için çok sayıda talep formu oluşturulabilir.
- **InventoryRequest -> RequestLog (One-to-Many):** Sistemdeki şeffaflığı sağlayan kritik bir unsurdur. Bir talep oluşturulduğunda ve onay/ret gibi statü değişikliklerine uğradığında bu ilişkinin child tablosu olan "RequestLog" içerisine; değişimi yapan kişi, eski durum, yeni durum ve yönetici notu kayıt olarak eklenir.

## 4. Talep Durum Akışı ve Stok Kontrol Mantığı
Taleplerin statü geçişleri (State Machine), iş kurallarının hatasız işletilmesi için uçtan uca kontrol edilmektedir. Durumlar; `pending` (Beklemede), `approved` (Onaylandı), `rejected` (Reddedildi), `delivered` (Teslim Edildi) ve `cancelled` (Kullanıcı Tarafından İptal Edildi) aşamalarından oluşur.

Bir talep, "pending" statüsünde oluşturulur. Yönetici bir talebi "approved" durumuna almak istediğinde, arka planda ilk olarak veritabanındaki `InventoryItem` tablosunda güncel stok sorgulanır. Talep edilen miktar, mevcut stok miktarından fazlaysa süreç durdurulur ve UI üzerinde "Stok Yetersiz" hatası döndürülür. Stok yeterliyse, aynı transaction (veritabanı işlemi) bloğu içerisinde hem stoktan talep edilen adet eksiltilir, hem talebin statüsü "approved" olarak güncellenir, hem de bu durum değişikliği "RequestLog" tablosuna eklenir. Bu üç işlemin aynı "commit" bloğuna yerleştirilmesi sayesinde, sunucu üzerinde oluşabilecek potansiyel bağlantı kopukluklarında veritabanı tutarsızlığının önüne geçilmiştir (ACID prensibi).

Reddedilme işlemi sırasında ise uygulanan kural gereği "manager_note" (yönetici notu) mutlak suretle form üzerinde zorunlu kılınmıştır. Boş not ile reddetme girişimi sunucu tarafında (`WTForms validation`) reddedilir. "Delivered" aşamasına sadece daha önceden "approved" statüsünde olan talepler geçebilir.

## 5. Yapay Zeka Destekli Geliştirme Sürecinde Tespit Edilen 2 Kritik Hata ve Alınan Aksiyonlar
Proje, kodlama aşamasında Google DeepMind teknolojisine sahip Antigravity asistanı ile "Pair Programming" formatında geliştirilmiştir. Bu verimli sürecin doğası gereği, yapay zekanın ürettiği ilk çözümler incelenmiş ve sistem mimarisine aykırı olan bazı eksik/hatalı algoritmalar manuel yönlendirmeler ile revize edilmiştir. Bu bağlamda, AI'ın yaptığı iki önemli hata ve alınan çözüm kararları aşağıda özetlenmiştir:

### 5.1. Kayıt Formunda Rol Seçimi Açığı (Privilege Escalation Hatası)
**Sorun:** Asistan, yetkilendirme formlarının temel yapısını tasarlarken, `/auth/register` (kayıt) arayüzündeki `RegistrationForm` sınıfına kullanıcının kendi "role" (rol) bilgisini seçebileceği bir dropdown (SelectField) alanı eklemiştir.
**Tehlikesi:** Bu durum, dışarıdan sisteme üye olmak isteyen rastgele bir kullanıcının, kayıt aşamasında "Admin" rolünü seçerek sistemi doğrudan ele geçirmesine sebep olacak devasa bir güvenlik açığı (Privilege Escalation) barındırıyordu.
**Müdahale:** Kod incelendikten sonra, form üzerindeki rol seçim alanı derhal kaldırılmıştır. Rota (route) mantığı, dışarıdan gelen rol parametresine kapalı hale getirilmiş ve kayıt olan her yeni kullanıcının veritabanına varsayılan (default) olarak "User" rolüyle yazılması garanti altına alınmıştır. Yönetici atamalarının yalnızca backend veya admin paneli üzerinden yetkililerce yapılması standartlaştırılmıştır.

### 5.2. Stok Düşme İşleminin Zamanlaması ve Transaction Hatası
**Sorun:** Asistanın ürettiği ilk iş mantığında, normal bir kullanıcı talep formu doldurup "Oluştur" butonuna bastığı saniye, sistem envanterdeki stoğu direkt olarak düşürmekteydi.
**Tehlikesi:** Bu mantık hatası, onaylanmamış ve belki de reddedilecek olan talepler yüzünden stokların "yapay" olarak tükenmiş gibi görünmesine yol açıyordu. Art niyetli bir kullanıcı, arka arkaya 50 adet talep oluşturarak depodaki stoğu kilitleyebilirdi (Denial of Inventory).
**Müdahale:** Sistem işleyişi revize edildi. Talep oluşturulma aşamasında ("pending") stok bakiyesine hiçbir müdahale yapılmaması sağlandı. Stok eksiltme kodu, yalnızca bir yöneticinin talebi inceleyip `/approve` (onaylama) butonuna bastığı bloğun içerisine kaydırıldı. İlgili `item.quantity -= req.quantity` satırı, ancak onaylama işleminde ve stok bakiyesi yeterliyse devreye girecek şekilde düzeltilerek iş mantığındaki (Business Logic) tutarsızlık kökünden çözülmüş oldu.
