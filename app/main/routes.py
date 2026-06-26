from flask import render_template
from flask_login import current_user
from app.main import main_bp

from app.models.inventory_item import InventoryItem
from app.models.inventory_request import InventoryRequest, RequestStatus
from app.models.user import User

@main_bp.route("/")
def index():
    stats = {}
    if current_user.is_authenticated:
        stats['total_items'] = InventoryItem.query.count()
        stats['critical_items'] = InventoryItem.query.filter(InventoryItem.quantity <= InventoryItem.critical_stock_level).count()
        stats['total_requests'] = InventoryRequest.query.count()
        stats['pending_requests'] = InventoryRequest.query.filter_by(status=RequestStatus.PENDING).count()
        stats['total_users'] = User.query.count()
        
    return render_template("main/index.html", stats=stats)
