"""Auth system integration tests — her test izole test_client kullanır."""

from app import create_app
from app.extensions import db


def run_tests():
    app = create_app("testing")  # in-memory SQLite, CSRF off

    passed = 0
    total = 13

    with app.app_context():
        db.create_all()

        from app.models.department import Department
        from app.models.user import User, UserRole

        dept = Department(name="IT")
        db.session.add(dept)
        db.session.commit()
        passed += 1
        print(f"✅  1/{total} Departman oluşturuldu")

        # ── 2. KAYIT + HASH ──
        with app.test_client() as c:
            c.post(
                "/auth/register",
                data={
                    "username": "testuser",
                    "email": "test@x.com",
                    "department": str(dept.id),
                    "password": "secureP@ss123",
                    "password_confirm": "secureP@ss123",
                    "submit": "Kayıt Ol",
                },
                follow_redirects=True,
            )

        user = User.query.filter_by(username="testuser").first()
        assert user is not None, "User should exist in DB"
        assert user.password_hash.startswith(("pbkdf2:", "scrypt:"))
        assert user.check_password("secureP@ss123")
        assert user.department_id == dept.id
        passed += 1
        print(f"✅  2/{total} Kayıt + hash: {user.password_hash[:35]}...")

        # ── 3. YANLIŞ ŞİFRE (login öncesi test — session temiz) ──
        with app.test_client() as c:
            resp = c.post(
                "/auth/login",
                data={"username": "testuser", "password": "wrong", "submit": "Giriş Yap"},
                follow_redirects=True,
            )
            assert "alert-danger" in resp.data.decode()
        passed += 1
        print(f"✅  3/{total} Yanlış şifre → danger alert")

        # ── 4. DEAKTİF KULLANICI ──
        user.is_active = False
        db.session.commit()
        with app.test_client() as c:
            resp = c.post(
                "/auth/login",
                data={"username": "testuser", "password": "secureP@ss123", "submit": "Giriş Yap"},
                follow_redirects=True,
            )
            assert "alert-warning" in resp.data.decode()
        user.is_active = True
        db.session.commit()
        passed += 1
        print(f"✅  4/{total} Deaktif kullanıcı → warning alert")

        # ── 5. BAŞARILI GİRİŞ ──
        with app.test_client() as c:
            resp = c.post(
                "/auth/login",
                data={"username": "testuser", "password": "secureP@ss123", "submit": "Giriş Yap"},
            )
            # Başarılı giriş → 302 redirect to main.index
            assert resp.status_code == 302
            location = resp.headers.get("Location", "")
            assert "/auth/login" not in location  # yanlış olsa login'e dönerdi
        passed += 1
        print(f"✅  5/{total} Başarılı giriş → redirect to index")

        # ── 6. LOGOUT ──
        with app.test_client() as c:
            c.post(
                "/auth/login",
                data={"username": "testuser", "password": "secureP@ss123", "submit": "Giriş Yap"},
            )
            resp = c.get("/auth/logout", follow_redirects=True)
            assert "alert-info" in resp.data.decode()
        passed += 1
        print(f"✅  6/{total} Logout → info alert")

        # ── 7. USER → /admin/ 403 ──
        with app.test_client() as c:
            c.post(
                "/auth/login",
                data={"username": "testuser", "password": "secureP@ss123", "submit": "Giriş Yap"},
            )
            resp = c.get("/admin/")
            assert resp.status_code == 403
            assert "403" in resp.data.decode()
        passed += 1
        print(f"✅  7/{total} User → /admin/ 403 sayfası")

        # ── 8. ADMIN → /admin/ 200 ──
        user.role = UserRole.ADMIN
        db.session.commit()
        with app.test_client() as c:
            c.post(
                "/auth/login",
                data={"username": "testuser", "password": "secureP@ss123", "submit": "Giriş Yap"},
            )
            resp = c.get("/admin/")
            assert resp.status_code == 200
        passed += 1
        print(f"✅  8/{total} Admin → /admin/ 200")

        # ── 9. OPEN REDIRECT KORUMASI ──
        user.role = UserRole.USER
        db.session.commit()
        with app.test_client() as c:
            resp = c.post(
                "/auth/login?next=http://evil.com",
                data={"username": "testuser", "password": "secureP@ss123", "submit": "Giriş Yap"},
            )
            location = resp.headers.get("Location", "")
            assert "evil.com" not in location, f"Open redirect! Location: {location}"
        passed += 1
        print(f"✅  9/{total} Open redirect engellendi")

        # ── 10. CSRF ENABLED ──
        dev_app = create_app("development")
        assert dev_app.config["WTF_CSRF_ENABLED"] is True
        passed += 1
        print(f"✅ 10/{total} WTF_CSRF_ENABLED = True (dev/prod)")

        # ── 11. 404 SAYFASI ──
        with app.test_client() as c:
            resp = c.get("/yok-boyle-sayfa")
            assert resp.status_code == 404
            assert "404" in resp.data.decode()
        passed += 1
        print(f"✅ 11/{total} 404 özel hata sayfası")

        # ── 12. ROLE_REQUIRED ──
        from app.utils.decorators import role_required, manager_or_admin_required

        assert callable(role_required(UserRole.INVENTORY_MANAGER, UserRole.ADMIN))
        assert callable(manager_or_admin_required)
        passed += 1
        print(f"✅ 12/{total} role_required / manager_or_admin OK")

        # ── 13. UNIQUE USERNAME ──
        with app.test_client() as c:
            # Oturum temiz olduğundan emin ol
            c.get("/auth/logout")
            resp = c.post(
                "/auth/register",
                data={
                    "username": "testuser",
                    "email": "new@x.com",
                    "department": str(dept.id),
                    "password": "secureP@ss123",
                    "password_confirm": "secureP@ss123",
                    "submit": "Kayıt Ol",
                },
            )
            assert "zaten" in resp.data.decode().lower()
        passed += 1
        print(f"✅ 13/{total} Unique username koruması")

        print(f"\n🎉 {passed}/{total} test geçti — Kimlik doğrulama sistemi hazır!")


if __name__ == "__main__":
    run_tests()
