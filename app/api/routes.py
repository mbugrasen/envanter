from flask import jsonify, current_app
from flask_login import login_required, current_user

from app.api import api_bp
from app.models.inventory_item import InventoryItem
from app.models.inventory_request import InventoryRequest

@api_bp.route("/v1/items", methods=["GET"])
def get_items():
    """Envanterdeki tüm ürünleri listeler."""
    items = InventoryItem.query.all()
    result = []
    for item in items:
        # Determine status based on critical stock level
        status = "critical" if item.is_critical else "normal"
        
        result.append({
            "id": item.id,
            "name": item.name,
            "category": item.category.name if item.category else None,
            "quantity": item.quantity,
            "critical_stock_level": item.critical_stock_level,
            "status": status
        })
    return jsonify(result), 200

@api_bp.route("/v1/requests/my", methods=["GET"])
@login_required
def get_my_requests():
    """Giriş yapmış kullanıcının taleplerini listeler."""
    requests = InventoryRequest.query.filter_by(user_id=current_user.id).order_by(InventoryRequest.created_at.desc()).all()
    result = []
    
    for req in requests:
        # Safely extract user info, explicitly EXCLUDING password_hash or anything sensitive
        user_info = {
            "id": req.user.id,
            "username": req.user.username,
            "email": req.user.email,
            "role": req.user.role.value
        }
        
        item_info = {
            "id": req.item.id,
            "name": req.item.name
        }
        
        result.append({
            "id": req.id,
            "quantity": req.quantity,
            "status": req.status.value,
            "request_note": req.request_note,
            "manager_note": req.manager_note,
            "created_at": req.created_at.isoformat() if req.created_at else None,
            "updated_at": req.updated_at.isoformat() if req.updated_at else None,
            "item": item_info,
            "user": user_info
        })
        
    return jsonify(result), 200
