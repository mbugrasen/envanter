/**
 * i18n.js — Client-side çoklu dil desteği
 * Desteklenen diller: Türkçe (tr), İngilizce (en), Rusça (ru)
 */

const TRANSLATIONS = {
    tr: {
        // Navbar
        "nav_inventory": "Envanter",
        "nav_requests": "Talepler",
        "nav_admin": "Yönetim",
        "nav_login": "Giriş",
        "nav_register": "Kayıt Ol",
        "nav_logout": "Çıkış Yap",
        "nav_brand": "Envanter Sistemi",

        // Main / Dashboard
        "main_title": "📦 Envanter ve Talep Takip Sistemi",
        "main_subtitle": "Envanter yönetimi ve talep süreçlerinizi tek bir yerden takip edin.",
        "btn_login": "Giriş Yap",
        "btn_register": "Kayıt Ol",
        "stat_total_items": "Toplam Ürün",
        "stat_critical": "Kritik Stok",
        "stat_total_requests": "Toplam Talep",
        "stat_pending": "Bekleyen Talep",
        "chart_title": "Genel Durum Grafiği",

        // Inventory
        "inv_title": "Envanter Listesi",
        "inv_add": "Yeni Ürün Ekle",
        "inv_quick_request": "Hızlı Talep Oluştur",
        "inv_search": "Ürün ara...",
        "inv_all_categories": "Tüm Kategoriler",
        "inv_filter_btn": "Ara / Filtrele",
        "inv_col_id": "ID",
        "inv_col_category": "Kategori",
        "inv_col_name": "Ürün Adı",
        "inv_col_desc": "Açıklama",
        "inv_col_critical": "Kritik Seviye",
        "inv_col_stock": "Mevcut Stok",
        "inv_col_status": "Durum",
        "inv_col_action": "İşlem",
        "inv_status_critical": "Kritik",
        "inv_status_ok": "Yeterli",
        "inv_request_btn": "Talep Et",
        "inv_empty": "Kayıtlı envanter kalemi bulunamadı.",

        // Footer
        "footer_text": "© 2026 Envanter ve Talep Takip Sistemi",

        // Admin
        "admin_title": "Sistem Yönetim Paneli",
        "admin_add_item": "Envantere Ürün Ekle",
        "admin_new_user": "Yeni Kullanıcı",
        "admin_tab_users": "Kullanıcı Yönetimi",
        "admin_tab_requests": "Tüm Talepler",
        "admin_tab_logs": "İşlem Geçmişi (Audit Log)",

        // Common
        "lang_name": "Türkçe"
    },
    en: {
        // Navbar
        "nav_inventory": "Inventory",
        "nav_requests": "Requests",
        "nav_admin": "Management",
        "nav_login": "Login",
        "nav_register": "Register",
        "nav_logout": "Logout",
        "nav_brand": "Inventory System",

        // Main / Dashboard
        "main_title": "📦 Inventory & Request Tracking System",
        "main_subtitle": "Manage your inventory and request processes from a single platform.",
        "btn_login": "Login",
        "btn_register": "Register",
        "stat_total_items": "Total Items",
        "stat_critical": "Critical Stock",
        "stat_total_requests": "Total Requests",
        "stat_pending": "Pending Requests",
        "chart_title": "System Overview Chart",

        // Inventory
        "inv_title": "Inventory List",
        "inv_add": "Add New Item",
        "inv_quick_request": "Quick Request",
        "inv_search": "Search items...",
        "inv_all_categories": "All Categories",
        "inv_filter_btn": "Search / Filter",
        "inv_col_id": "ID",
        "inv_col_category": "Category",
        "inv_col_name": "Item Name",
        "inv_col_desc": "Description",
        "inv_col_critical": "Critical Level",
        "inv_col_stock": "Current Stock",
        "inv_col_status": "Status",
        "inv_col_action": "Action",
        "inv_status_critical": "Critical",
        "inv_status_ok": "Sufficient",
        "inv_request_btn": "Request",
        "inv_empty": "No inventory items found.",

        // Footer
        "footer_text": "© 2026 Inventory & Request Tracking System",

        // Admin
        "admin_title": "System Management Panel",
        "admin_add_item": "Add Item to Inventory",
        "admin_new_user": "New User",
        "admin_tab_users": "User Management",
        "admin_tab_requests": "All Requests",
        "admin_tab_logs": "Audit Log",

        // Common
        "lang_name": "English"
    },
    ru: {
        // Navbar
        "nav_inventory": "Инвентарь",
        "nav_requests": "Заявки",
        "nav_admin": "Управление",
        "nav_login": "Вход",
        "nav_register": "Регистрация",
        "nav_logout": "Выход",
        "nav_brand": "Система Инвентаря",

        // Main / Dashboard
        "main_title": "📦 Система Учёта Инвентаря и Заявок",
        "main_subtitle": "Управляйте инвентарём и заявками на единой платформе.",
        "btn_login": "Войти",
        "btn_register": "Регистрация",
        "stat_total_items": "Всего товаров",
        "stat_critical": "Критический запас",
        "stat_total_requests": "Всего заявок",
        "stat_pending": "Ожидающие заявки",
        "chart_title": "Общая сводка",

        // Inventory
        "inv_title": "Список Инвентаря",
        "inv_add": "Добавить товар",
        "inv_quick_request": "Быстрая заявка",
        "inv_search": "Поиск товаров...",
        "inv_all_categories": "Все категории",
        "inv_filter_btn": "Поиск / Фильтр",
        "inv_col_id": "ID",
        "inv_col_category": "Категория",
        "inv_col_name": "Название",
        "inv_col_desc": "Описание",
        "inv_col_critical": "Критический уровень",
        "inv_col_stock": "Текущий запас",
        "inv_col_status": "Статус",
        "inv_col_action": "Действие",
        "inv_status_critical": "Критический",
        "inv_status_ok": "Достаточно",
        "inv_request_btn": "Заказать",
        "inv_empty": "Элементы инвентаря не найдены.",

        // Footer
        "footer_text": "© 2026 Система Учёта Инвентаря и Заявок",

        // Admin
        "admin_title": "Панель Управления",
        "admin_add_item": "Добавить товар",
        "admin_new_user": "Новый пользователь",
        "admin_tab_users": "Управление пользователями",
        "admin_tab_requests": "Все заявки",
        "admin_tab_logs": "Журнал операций",

        // Common
        "lang_name": "Русский"
    }
};

function setLanguage(lang) {
    if (!TRANSLATIONS[lang]) lang = 'tr';
    localStorage.setItem('lang', lang);

    // data-i18n attribute'ı olan tüm elementleri çevir
    document.querySelectorAll('[data-i18n]').forEach(el => {
        const key = el.getAttribute('data-i18n');
        if (TRANSLATIONS[lang][key]) {
            // placeholder ise
            if (el.tagName === 'INPUT' && el.hasAttribute('placeholder')) {
                el.placeholder = TRANSLATIONS[lang][key];
            } else {
                el.textContent = TRANSLATIONS[lang][key];
            }
        }
    });

    // Aktif dili göster
    const activeLangEl = document.getElementById('active-lang-name');
    if (activeLangEl) {
        activeLangEl.textContent = TRANSLATIONS[lang].lang_name;
    }
}

document.addEventListener('DOMContentLoaded', () => {
    // URL'den lang parametresini oku
    const urlParams = new URLSearchParams(window.location.search);
    const urlLang = urlParams.get('lang');
    
    if (urlLang && TRANSLATIONS[urlLang]) {
        localStorage.setItem('lang', urlLang);
        // URL'den lang parametresini temizle (temiz URL)
        const url = new URL(window.location);
        url.searchParams.delete('lang');
        window.history.replaceState({}, '', url);
    }
    
    const savedLang = localStorage.getItem('lang') || 'tr';
    setLanguage(savedLang);

    // Dil butonlarını dinle
    document.querySelectorAll('[data-lang]').forEach(btn => {
        btn.addEventListener('click', (e) => {
            e.preventDefault();
            setLanguage(btn.getAttribute('data-lang'));
        });
    });
});
