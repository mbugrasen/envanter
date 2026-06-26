from flask import render_template
from flask_login import login_required, current_user

from app.inventory import inventory_bp
from app.models.inventory_item import InventoryItem

from flask import request
from app.models.category import Category

@inventory_bp.route("/")
@login_required
def index():
    # Envanterdeki ürünleri filtreleme, arama ve sayfalama ile getir
    page = request.args.get('page', 1, type=int)
    q = request.args.get('q', '').strip()
    category_id = request.args.get('category_id', '', type=int)
    
    query = InventoryItem.query
    
    if q:
        query = query.filter(InventoryItem.name.ilike(f'%{q}%'))
        
    if category_id:
        query = query.filter(InventoryItem.category_id == category_id)
        
    # Sayfalama
    pagination = query.order_by(InventoryItem.name).paginate(page=page, per_page=10, error_out=False)
    items = pagination.items
    
    # Filtre dropdown'u için kategoriler
    categories = Category.query.order_by(Category.name).all()
    
    return render_template("inventory/index.html", items=items, pagination=pagination, categories=categories, q=q, category_id=category_id)

@inventory_bp.route("/<int:item_id>")
@login_required
def detail(item_id):
    """Ürün detay sayfası."""
    from app.models.user import UserRole
    item = InventoryItem.query.get_or_404(item_id)
    is_manager = current_user.role in (UserRole.INVENTORY_MANAGER, UserRole.ADMIN)
    return render_template("inventory/detail.html", item=item, is_manager=is_manager)

@inventory_bp.route("/add-stock/<int:item_id>", methods=["POST"])
@login_required
def add_stock(item_id):
    """Mevcut ürüne stok ekler."""
    from flask import request, redirect, url_for, flash
    from app.extensions import db
    from app.models.user import UserRole
    from app.models.request_log import RequestLog
    
    # Sadece yetkililer yapabilir
    if current_user.role not in (UserRole.INVENTORY_MANAGER, UserRole.ADMIN):
        flash("Bu işlemi yapmak için yetkiniz yok.", "danger")
        return redirect(url_for('inventory.detail', item_id=item_id))
        
    item = InventoryItem.query.get_or_404(item_id)
    
    try:
        quantity_to_add = int(request.form.get("quantity_to_add", 0))
    except ValueError:
        quantity_to_add = 0
        
    if quantity_to_add <= 0:
        flash("Lütfen 0'dan büyük, geçerli bir miktar giriniz.", "warning")
        return redirect(url_for('inventory.detail', item_id=item_id))
        
    # Stok ekleme ve loglama
    item.quantity += quantity_to_add
    
    log = RequestLog(
        request_id=None, # Bu bir talep değişimi değil, direkt stok girişi
        changed_by=current_user.id,
        old_status="N/A",
        new_status="N/A",
        note=f"Stok girişi yapıldı (+{quantity_to_add} adet)"
    )
    db.session.add(log)
    db.session.commit()
    
    flash("Stok başarıyla güncellendi.", "success")
    return redirect(url_for('inventory.detail', item_id=item_id))

@inventory_bp.route("/create", methods=["GET", "POST"])
@login_required
def create():
    """Yeni ürün ekleme sayfası."""
    from app.inventory.forms import InventoryItemForm
    from app.models.category import Category
    from app.models.user import UserRole
    from flask import request, redirect, url_for, flash
    from app.extensions import db

    if current_user.role not in (UserRole.INVENTORY_MANAGER, UserRole.ADMIN):
        flash("Yeni ürün eklemek için yetkiniz yok.", "danger")
        return redirect(url_for('inventory.index'))

    form = InventoryItemForm()
    # Kategori listesini doldur
    categories = Category.query.order_by(Category.name).all()
    form.category_id.choices = [(c.id, c.name) for c in categories]
    # Eğer hiç kategori yoksa, boş bir kategori listesiyle çöker, geçici bir kategori koyalım veya hata verelim
    if not categories:
        flash("Sistemde hiç kategori bulunamadı! Önce bir kategori oluşturulmalı.", "warning")

    if form.validate_on_submit():
        item = InventoryItem(
            name=form.name.data,
            description=form.description.data,
            category_id=form.category_id.data,
            quantity=form.quantity.data,
            critical_stock_level=form.critical_stock_level.data,
            location=form.location.data
        )
        db.session.add(item)
        db.session.commit()
        flash(f"'{item.name}' isimli yeni ürün sisteme eklendi.", "success")
        return redirect(url_for('inventory.index'))

    return render_template("inventory/create.html", form=form)
