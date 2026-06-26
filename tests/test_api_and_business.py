import pytest
from app.extensions import db
from app.models.user import User
from app.models.inventory_item import InventoryItem
from app.models.inventory_request import InventoryRequest, RequestStatus
from app.models.request_log import RequestLog

# 1) Kullanıcı kaydı başarılı mı?
def test_user_registration(client, init_db):
    dept_id = init_db["dept"].id
    response = client.post("/auth/register", data={
        "username": "newuser",
        "email": "new@example.com",
        "department": str(dept_id),
        "password": "securepassword",
        "password_confirm": "securepassword",
        "submit": "Kayıt Ol"
    }, follow_redirects=True)
    
    assert response.status_code == 200
    user = User.query.filter_by(username="newuser").first()
    assert user is not None
    assert user.email == "new@example.com"

# 2) Şifre hashlenerek mi saklanıyor? (Düz metin kontrolü)
def test_password_is_hashed(init_db):
    user = init_db["user"]
    # Check that it's not stored in plain text
    assert user.password_hash != "userpass"
    # Check that it starts with a known hash identifier (e.g. scrypt or pbkdf2)
    assert user.password_hash.startswith("scrypt:") or user.password_hash.startswith("pbkdf2:")
    # Check that the verification works
    assert user.check_password("userpass") is True

# 3) Doğru bilgilerle giriş yapılabiliyor mu?
def test_login_successful(client, init_db):
    response = client.post("/auth/login", data={
        "username": "testuser",
        "password": "userpass",
        "submit": "Giriş Yap"
    }, follow_redirects=True)
    
    assert response.status_code == 200
    html = response.data.decode()
    # If login is successful, it redirects to index which doesn't have the login form
    assert "Kayıt Ol" not in html
    assert "Çıkış Yap" in html or "Profil" in html or "Talepler" in html # Check for something that indicates logged in state

# 4) Normal kullanıcı admin sayfasına erişmeye çalıştığında 403 hatası alıyor mu?
def test_normal_user_admin_access_denied(client, init_db):
    # Log in as normal user
    client.post("/auth/login", data={
        "username": "testuser",
        "password": "userpass",
        "submit": "Giriş Yap"
    })
    
    # Try to access admin panel
    response = client.get("/admin/")
    assert response.status_code == 403

# 5) Yetkili kullanıcı ürün ekleyebiliyor mu?
# As we haven't built the specific item adding route for admin yet, we will test adding an item programmatically
# and verify it's accessible through the API.
def test_admin_can_add_item_and_api_returns_it(client, init_db):
    # Log in as admin
    client.post("/auth/login", data={
        "username": "admin",
        "password": "adminpass",
        "submit": "Giriş Yap"
    })
    
    # Since we haven't implemented the admin UI route for creating items in this task, 
    # we'll simulate the admin adding an item via DB model directly to test the API endpoint
    new_item = InventoryItem(name="Test Laptop", quantity=5, critical_stock_level=2)
    db.session.add(new_item)
    db.session.commit()
    
    # Check API
    response = client.get("/api/v1/items")
    assert response.status_code == 200
    data = response.get_json()
    assert len(data) == 1
    assert data[0]["name"] == "Test Laptop"
    assert data[0]["quantity"] == 5
    assert data[0]["status"] == "normal" # 5 is > 2

# 6) Kullanıcı geçerli bir talep oluşturabiliyor mu?
def test_user_can_create_valid_request(client, init_db, app):
    # Create an item first
    with app.app_context():
        item = InventoryItem(name="Mouse", quantity=10, critical_stock_level=2)
        db.session.add(item)
        db.session.commit()
        item_id = item.id

    # Log in
    client.post("/auth/login", data={
        "username": "testuser",
        "password": "userpass",
        "submit": "Giriş Yap"
    })
    
    # Create request
    response = client.post("/requests/create", data={
        "item_id": str(item_id),
        "quantity": "2",
        "request_note": "Need for work",
        "submit": "Talep Oluştur"
    }, follow_redirects=True)
    
    assert response.status_code == 200
    
    with app.app_context():
        req = InventoryRequest.query.first()
        assert req is not None
        assert req.quantity == 2
        assert req.status == RequestStatus.PENDING
        assert req.user_id == init_db["user"].id

# 7) Stok yetersizken onay engelleniyor mu?
def test_approval_blocked_when_insufficient_stock(client, init_db, app):
    # Setup data
    with app.app_context():
        # Item with 1 stock
        item = InventoryItem(name="Monitor", quantity=1, critical_stock_level=0)
        db.session.add(item)
        db.session.commit()
        
        item_id_var = item.id
        
        # Request for 2
        req = InventoryRequest(
            user_id=init_db["user"].id,
            item_id=item_id_var,
            quantity=2,
            status=RequestStatus.PENDING
        )
        db.session.add(req)
        db.session.commit()
        req_id = req.id
        
    # Log in as admin
    client.post("/auth/login", data={
        "username": "admin",
        "password": "adminpass",
        "submit": "Giriş Yap"
    })
    
    # Try to approve
    response = client.post(f"/requests/{req_id}/approve", data={
        "submit": "Onayla"
    }, follow_redirects=True)
    
    assert response.status_code == 200
    html = response.data.decode()
    assert "yetersiz" in html.lower() or "stok yetersiz" in html.lower()
    
    with app.app_context():
        # Verify it's still pending
        req = db.session.get(InventoryRequest, req_id)
        assert req.status == RequestStatus.PENDING
        # Stock should still be 1
        item = db.session.get(InventoryItem, item_id_var)
        assert item.quantity == 1

# 8) Talep durumu değiştiğinde log (RequestLog) oluşuyor mu?
def test_request_log_created_on_status_change(client, init_db, app):
    # Setup data
    with app.app_context():
        item = InventoryItem(name="Keyboard", quantity=10, critical_stock_level=0)
        db.session.add(item)
        db.session.commit()
        
        # User creates a request (this should generate the first log)
        req = InventoryRequest(
            user_id=init_db["user"].id,
            item_id=item.id,
            quantity=1,
            status=RequestStatus.PENDING
        )
        db.session.add(req)
        db.session.commit()
        
        # Log generation for creation is handled in the route normally, 
        # but since we bypass it here, let's test the rejection route instead.
        req_id = req.id

    # Log in as admin
    client.post("/auth/login", data={
        "username": "admin",
        "password": "adminpass",
        "submit": "Giriş Yap"
    })
    
    # Reject request
    response = client.post(f"/requests/{req_id}/reject", data={
        "manager_note": "Not needed right now.",
        "submit": "Reddet"
    }, follow_redirects=True)
    
    with app.app_context():
        req = db.session.get(InventoryRequest, req_id)
        assert req.status == RequestStatus.REJECTED
        
        # Check logs
        logs = RequestLog.query.filter_by(request_id=req_id).all()
        assert len(logs) >= 1
        
        # The latest log should be the rejection
        latest_log = logs[-1]
        assert latest_log.old_status == "pending"
        assert latest_log.new_status == "rejected"
        assert latest_log.note == "Not needed right now."
        assert latest_log.changed_by == init_db["admin"].id

# API Safety Test: verify password_hash is not in the response
def test_api_my_requests_excludes_sensitive_info(client, init_db, app):
    with app.app_context():
        item = InventoryItem(name="Webcam", quantity=5, critical_stock_level=1)
        db.session.add(item)
        db.session.commit()
        
        req = InventoryRequest(
            user_id=init_db["user"].id,
            item_id=item.id,
            quantity=1,
            status=RequestStatus.PENDING
        )
        db.session.add(req)
        db.session.commit()
    
    # Log in
    client.post("/auth/login", data={
        "username": "testuser",
        "password": "userpass",
        "submit": "Giriş Yap"
    })
    
    response = client.get("/api/v1/requests/my")
    assert response.status_code == 200
    data = response.get_json()
    assert len(data) == 1
    
    user_data = data[0]["user"]
    assert "id" in user_data
    assert "username" in user_data
    assert "password_hash" not in user_data
    assert "password" not in user_data
    
    # Check the actual string response to be absolutely sure
    assert b"password_hash" not in response.data
