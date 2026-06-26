import pytest
from app import create_app
from app.extensions import db
from app.models.department import Department
from app.models.user import User, UserRole

@pytest.fixture
def app():
    """Create and configure a new app instance for each test."""
    app = create_app('testing')
    app.config.update({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
        "WTF_CSRF_ENABLED": False,
    })

    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()

@pytest.fixture
def client(app):
    """A test client for the app."""
    return app.test_client()

@pytest.fixture
def init_db(app):
    """Initialize test database with basic data."""
    dept = Department(name="IT", description="Information Technology")
    db.session.add(dept)
    db.session.commit()
    
    admin_user = User(
        username="admin", 
        email="admin@example.com", 
        role=UserRole.ADMIN,
        department_id=dept.id
    )
    admin_user.set_password("adminpass")
    
    normal_user = User(
        username="testuser", 
        email="user@example.com", 
        role=UserRole.USER,
        department_id=dept.id
    )
    normal_user.set_password("userpass")
    
    db.session.add_all([admin_user, normal_user])
    db.session.commit()
    
    return {
        "dept": dept,
        "admin": admin_user,
        "user": normal_user
    }
