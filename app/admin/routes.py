from flask import render_template, request, redirect, url_for, flash, abort
from flask_login import current_user

from app.extensions import db
from app.admin import admin_bp
from app.utils.decorators import admin_required
from app.models.user import User, UserRole
from app.models.inventory_request import InventoryRequest
from app.models.request_log import RequestLog


@admin_bp.route("/")
@admin_required
def index():
    """Admin paneli ana sayfası. Kullanıcılar, talepler ve loglar listelenir."""
    # Tüm kullanıcıları getir (Kendisi hariç veya dahil, listelemek için)
    users = User.query.order_by(User.id).all()
    
    # Tüm talepleri getir
    requests = InventoryRequest.query.order_by(InventoryRequest.created_at.desc()).all()
    
    # Tüm işlem geçmişini getir
    logs = RequestLog.query.order_by(RequestLog.created_at.desc()).limit(100).all()
    
    return render_template(
        "admin/index.html", 
        users=users, 
        requests=requests, 
        logs=logs,
        UserRole=UserRole # Template'de enum kontrolü için
    )


@admin_bp.route("/update_role/<int:user_id>", methods=["POST"])
@admin_required
def update_role(user_id):
    """Kullanıcının yetki rolünü günceller."""
    user = db.session.get(User, user_id)
    if not user:
        abort(404)
        
    # Kendi rolünü düşürmesini engellemek isteyebiliriz
    if user.id == current_user.id:
        flash("Kendi rolünüzü değiştiremezsiniz.", "warning")
        return redirect(url_for('admin.index'))
        
    new_role = request.form.get("role")
    
    # Enum doğrulaması
    try:
        user.role = UserRole(new_role)
        db.session.commit()
        flash(f"{user.username} kullanıcısının rolü '{new_role}' olarak güncellendi.", "success")
    except ValueError:
        flash("Geçersiz rol seçimi.", "danger")
        
    return redirect(url_for('admin.index'))


@admin_bp.route("/user/delete/<int:user_id>", methods=["POST"])
@admin_required
def delete_user(user_id):
    """Kullanıcıyı sistemden tamamen siler."""
    user = db.session.get(User, user_id)
    if not user:
        abort(404)
        
    if user.id == current_user.id:
        flash("Kendinizi silemezsiniz.", "danger")
        return redirect(url_for('admin.index'))
        
    db.session.delete(user)
    db.session.commit()
    flash(f"'{user.username}' kullanıcısı silindi.", "success")
    return redirect(url_for('admin.index'))


@admin_bp.route("/user/create", methods=["POST"])
@admin_required
def create_user():
    """Admin panelinden yeni kullanıcı oluşturur."""
    username = request.form.get("username")
    email = request.form.get("email")
    password = request.form.get("password")
    role_val = request.form.get("role", "user")
    
    if User.query.filter_by(username=username).first() or User.query.filter_by(email=email).first():
        flash("Bu kullanıcı adı veya e-posta zaten kullanımda.", "danger")
        return redirect(url_for('admin.index'))
        
    new_user = User(username=username, email=email)
    new_user.set_password(password)
    
    try:
        new_user.role = UserRole(role_val)
    except ValueError:
        new_user.role = UserRole.USER
        
    db.session.add(new_user)
    db.session.commit()
    
    flash(f"'{username}' kullanıcısı başarıyla eklendi.", "success")
    return redirect(url_for('admin.index'))
