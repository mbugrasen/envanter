"""
Talep Yönetimi Route'ları (requests blueprint)
===============================================

İş kuralları:
  1. Talep Oluşturma   → Giriş yapmış her kullanıcı, miktar ≥ 1, ilk durum "pending"
  2. Talep Onaylama     → Sadece inventory_manager / admin; stok kontrolü + stok düşme
  3. Talep Reddetme     → Sadece inventory_manager / admin; manager_note zorunlu
  4. Teslim İşlemi      → Sadece "approved" → "delivered" geçişi
  5. Talep İptali       → Sadece talep sahibi, sadece "pending" durumda
  6. Loglama            → Her durum değişikliği RequestLog tablosuna yazılır
"""

from flask import render_template, redirect, url_for, flash, abort
from flask_login import login_required, current_user

from app.extensions import db
from app.models.inventory_item import InventoryItem
from app.models.inventory_request import InventoryRequest, RequestStatus
from app.models.request_log import RequestLog
from app.requests import requests_bp
from app.requests.forms import CreateRequestForm, ManagerNoteForm, RejectForm
from app.utils.decorators import manager_or_admin_required


# ─────────────────────────────────────────────────────────────
#  Yardımcı: Durum değişikliği günlüğü oluşturur
# ─────────────────────────────────────────────────────────────
def _log_status_change(
    request_obj: InventoryRequest,
    old_status: RequestStatus,
    new_status: RequestStatus,
    user_id: int,
    note: str = "",
) -> None:
    """Her durum geçişinde RequestLog kaydı oluşturur.

    Bu fonksiyon commit YAPMAZ — çağıran taraf tek bir
    transaction içinde tüm değişiklikleri commit'ler.
    """
    log = RequestLog(
        request_id=request_obj.id,
        changed_by=user_id,
        old_status=old_status.value,
        new_status=new_status.value,
        note=note,
    )
    db.session.add(log)


# ─────────────────────────────────────────────────────────────
#  1. TALEP LİSTESİ (Kullanıcı kendi taleplerini görür)
# ─────────────────────────────────────────────────────────────
@requests_bp.route("/")
@login_required
def index():
    """Giriş yapmış kullanıcının kendi taleplerini listeler."""
    user_requests = (
        InventoryRequest.query
        .filter_by(user_id=current_user.id)
        .order_by(InventoryRequest.created_at.desc())
        .all()
    )
    return render_template("requests/index.html", requests=user_requests)


# ─────────────────────────────────────────────────────────────
#  YÖNETİCİ PANELİ (Tüm bekleyen talepleri görür)
# ─────────────────────────────────────────────────────────────
@requests_bp.route("/manage")
@manager_or_admin_required
def manage():
    """inventory_manager ve admin rolündeki kullanıcılar
    tüm talepleri durum filtresiyle görüntüler."""
    all_requests = (
        InventoryRequest.query
        .order_by(InventoryRequest.created_at.desc())
        .all()
    )
    return render_template("requests/manage.html", requests=all_requests)


# ─────────────────────────────────────────────────────────────
#  2. TALEP OLUŞTURMA
#     Kural: Giriş yapmış kullanıcılar, miktar ≥ 1, durum "pending"
# ─────────────────────────────────────────────────────────────
@requests_bp.route("/create", methods=["GET", "POST"])
@login_required
def create():
    """Yeni envanter talebi oluşturur."""
    form = CreateRequestForm()

    if form.validate_on_submit():
        # Kalem veritabanında var mı kontrol et
        item = db.session.get(InventoryItem, form.item_id.data)
        if item is None:
            flash("Seçilen envanter kalemi bulunamadı.", "danger")
            return redirect(url_for("requests.create"))

        # Talep oluştur — ilk durum her zaman PENDING
        new_request = InventoryRequest(
            user_id=current_user.id,
            item_id=item.id,
            quantity=form.quantity.data,
            status=RequestStatus.PENDING,
            request_note=form.request_note.data or "",
        )
        db.session.add(new_request)
        db.session.flush()  # ID ataması için

        # İlk log kaydı: oluşturma
        _log_status_change(
            request_obj=new_request,
            old_status=RequestStatus.PENDING,
            new_status=RequestStatus.PENDING,
            user_id=current_user.id,
            note="Talep oluşturuldu.",
        )

        db.session.commit()
        flash("Talebiniz başarıyla oluşturuldu.", "success")
        return redirect(url_for("requests.index"))

    return render_template("requests/create.html", form=form)


# ─────────────────────────────────────────────────────────────
#  TALEP DETAYI
# ─────────────────────────────────────────────────────────────
@requests_bp.route("/<int:request_id>")
@login_required
def detail(request_id: int):
    """Talep detayını ve durum geçmişini gösterir."""
    req = db.session.get(InventoryRequest, request_id)
    if req is None:
        abort(404)

    # Kullanıcı ya talep sahibi ya da yetkili olmalı
    from app.models.user import UserRole

    is_owner = req.user_id == current_user.id
    is_manager = current_user.role in (UserRole.INVENTORY_MANAGER, UserRole.ADMIN)

    if not is_owner and not is_manager:
        abort(403)

    approve_form = ManagerNoteForm()
    reject_form = RejectForm()
    deliver_form = ManagerNoteForm()

    return render_template(
        "requests/detail.html",
        req=req,
        is_owner=is_owner,
        is_manager=is_manager,
        approve_form=approve_form,
        reject_form=reject_form,
        deliver_form=deliver_form,
    )


# ─────────────────────────────────────────────────────────────
#  3. TALEP ONAYLAMA
#     Kural: Sadece inventory_manager / admin
#            Stok kontrolü yapılır, yeterliyse stok düşülür
#            Durum: pending → approved
# ─────────────────────────────────────────────────────────────
@requests_bp.route("/<int:request_id>/approve", methods=["POST"])
@manager_or_admin_required
def approve(request_id: int):
    """Talebi onaylar ve stoktan düşer."""
    req = db.session.get(InventoryRequest, request_id)
    if req is None:
        abort(404)

    # Sadece "pending" durumundaki talepler onaylanabilir
    if req.status != RequestStatus.PENDING:
        flash("Yalnızca 'Beklemede' durumundaki talepler onaylanabilir.", "warning")
        return redirect(url_for("requests.detail", request_id=request_id))

    item = req.item

    # ── STOK KONTROLÜ ──────────────────────────────────────
    # Stok yetersizse onay engellenir
    if item.quantity < req.quantity:
        flash(
            f"Stok yetersiz! Mevcut: {item.quantity}, Talep: {req.quantity}.",
            "danger",
        )
        return redirect(url_for("requests.detail", request_id=request_id))

    # ── STOK DÜŞME + DURUM GÜNCELLEMESİ ───────────────────
    # Aynı transaction içinde hem stok hem durum güncellenir
    form = ManagerNoteForm()
    old_status = req.status

    item.quantity -= req.quantity          # Stoktan düş
    req.status = RequestStatus.APPROVED    # Durumu güncelle
    req.manager_note = form.manager_note.data or ""

    _log_status_change(
        request_obj=req,
        old_status=old_status,
        new_status=RequestStatus.APPROVED,
        user_id=current_user.id,
        note=req.manager_note or "Talep onaylandı.",
    )

    db.session.commit()
    flash("Talep onaylandı ve stok güncellendi.", "success")
    return redirect(url_for("requests.detail", request_id=request_id))


# ─────────────────────────────────────────────────────────────
#  4. TALEP REDDETME
#     Kural: Sadece inventory_manager / admin
#            manager_note ZORUNLU
#            Durum: pending → rejected
# ─────────────────────────────────────────────────────────────
@requests_bp.route("/<int:request_id>/reject", methods=["POST"])
@manager_or_admin_required
def reject(request_id: int):
    """Talebi reddeder — gerekçe notu zorunludur."""
    req = db.session.get(InventoryRequest, request_id)
    if req is None:
        abort(404)

    if req.status != RequestStatus.PENDING:
        flash("Yalnızca 'Beklemede' durumundaki talepler reddedilebilir.", "warning")
        return redirect(url_for("requests.detail", request_id=request_id))

    form = RejectForm()

    # Red gerekçesi boş olamaz — form validasyonu
    if not form.validate_on_submit():
        flash("Red gerekçesi zorunludur.", "danger")
        return redirect(url_for("requests.detail", request_id=request_id))

    old_status = req.status
    req.status = RequestStatus.REJECTED
    req.manager_note = form.manager_note.data

    _log_status_change(
        request_obj=req,
        old_status=old_status,
        new_status=RequestStatus.REJECTED,
        user_id=current_user.id,
        note=req.manager_note,
    )

    db.session.commit()
    flash("Talep reddedildi.", "info")
    return redirect(url_for("requests.detail", request_id=request_id))


# ─────────────────────────────────────────────────────────────
#  5. TESLİM İŞLEMİ
#     Kural: Sadece "approved" → "delivered" geçişi yapılabilir
# ─────────────────────────────────────────────────────────────
@requests_bp.route("/<int:request_id>/deliver", methods=["POST"])
@manager_or_admin_required
def deliver(request_id: int):
    """Onaylanmış talebi teslim edildi olarak işaretler."""
    req = db.session.get(InventoryRequest, request_id)
    if req is None:
        abort(404)

    # Sadece "approved" durumundaki talepler teslim edilebilir
    if req.status != RequestStatus.APPROVED:
        flash(
            "Yalnızca 'Onaylandı' durumundaki talepler teslim edilebilir.",
            "warning",
        )
        return redirect(url_for("requests.detail", request_id=request_id))

    form = ManagerNoteForm()
    old_status = req.status
    req.status = RequestStatus.DELIVERED
    req.manager_note = form.manager_note.data or req.manager_note

    _log_status_change(
        request_obj=req,
        old_status=old_status,
        new_status=RequestStatus.DELIVERED,
        user_id=current_user.id,
        note="Teslim edildi.",
    )

    db.session.commit()
    flash("Talep teslim edildi olarak işaretlendi.", "success")
    return redirect(url_for("requests.detail", request_id=request_id))


# ─────────────────────────────────────────────────────────────
#  6. TALEP İPTALİ
#     Kural: Sadece talep sahibi yapabilir
#            Sadece "pending" durumunda iptal edilebilir
# ─────────────────────────────────────────────────────────────
@requests_bp.route("/<int:request_id>/cancel", methods=["POST"])
@login_required
def cancel(request_id: int):
    """Kullanıcı kendi beklemedeki talebini iptal eder."""
    req = db.session.get(InventoryRequest, request_id)
    if req is None:
        abort(404)

    # ── SAHİPLİK KONTROLÜ ─────────────────────────────────
    # Kullanıcı sadece KENDİ talebini iptal edebilir
    if req.user_id != current_user.id:
        abort(403)

    # ── DURUM KONTROLÜ ─────────────────────────────────────
    # Sadece "pending" durumundaki talepler iptal edilebilir
    if req.status != RequestStatus.PENDING:
        flash(
            "Yalnızca 'Beklemede' durumundaki talepler iptal edilebilir.",
            "warning",
        )
        return redirect(url_for("requests.detail", request_id=request_id))

    old_status = req.status
    req.status = RequestStatus.CANCELLED

    _log_status_change(
        request_obj=req,
        old_status=old_status,
        new_status=RequestStatus.CANCELLED,
        user_id=current_user.id,
        note="Kullanıcı tarafından iptal edildi.",
    )

    db.session.commit()
    flash("Talebiniz iptal edildi.", "info")
    return redirect(url_for("requests.index"))
