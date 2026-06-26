from flask_wtf import FlaskForm
from wtforms import (
    BooleanField,
    PasswordField,
    SelectField,
    StringField,
    SubmitField,
)
from wtforms.validators import (
    DataRequired,
    Email,
    EqualTo,
    Length,
    ValidationError,
)

from app.models.user import User


class LoginForm(FlaskForm):
    """Kullanıcı giriş formu."""

    username = StringField(
        "Kullanıcı Adı",
        validators=[DataRequired(message="Kullanıcı adı gereklidir.")],
        render_kw={"placeholder": "Kullanıcı adınız", "autofocus": True},
    )
    password = PasswordField(
        "Şifre",
        validators=[DataRequired(message="Şifre gereklidir.")],
        render_kw={"placeholder": "Şifreniz"},
    )
    remember = BooleanField("Beni Hatırla")
    submit = SubmitField("Giriş Yap")


class RegistrationForm(FlaskForm):
    """Yeni kullanıcı kayıt formu."""

    username = StringField(
        "Kullanıcı Adı",
        validators=[
            DataRequired(message="Kullanıcı adı gereklidir."),
            Length(
                min=3,
                max=64,
                message="Kullanıcı adı 3–64 karakter arasında olmalıdır.",
            ),
        ],
        render_kw={"placeholder": "Kullanıcı adınız", "autofocus": True},
    )
    email = StringField(
        "E-posta",
        validators=[
            DataRequired(message="E-posta adresi gereklidir."),
            Email(message="Geçerli bir e-posta adresi giriniz."),
        ],
        render_kw={"placeholder": "ornek@email.com"},
    )
    department = SelectField(
        "Departman",
        coerce=int,
        validators=[DataRequired(message="Departman seçimi gereklidir.")],
    )
    password = PasswordField(
        "Şifre",
        validators=[
            DataRequired(message="Şifre gereklidir."),
            Length(
                min=8,
                message="Şifre en az 8 karakter uzunluğunda olmalıdır.",
            ),
        ],
        render_kw={"placeholder": "En az 8 karakter"},
    )
    password_confirm = PasswordField(
        "Şifre (Tekrar)",
        validators=[
            DataRequired(message="Şifre tekrarı gereklidir."),
            EqualTo("password", message="Şifreler eşleşmiyor."),
        ],
        render_kw={"placeholder": "Şifrenizi tekrarlayın"},
    )
    submit = SubmitField("Kayıt Ol")

    def __init__(self, *args, **kwargs):
        """Populate department choices dynamically."""
        super().__init__(*args, **kwargs)
        from app.models.department import Department

        departments = Department.query.order_by(Department.name).all()
        self.department.choices = [(0, "-- Departman Seçiniz --")] + [
            (d.id, d.name) for d in departments
        ]

    # ── Custom validators ───────────────────────────────────
    def validate_username(self, field):
        if User.query.filter_by(username=field.data).first():
            raise ValidationError("Bu kullanıcı adı zaten kullanılıyor.")

    def validate_email(self, field):
        if User.query.filter_by(email=field.data).first():
            raise ValidationError("Bu e-posta adresi zaten kayıtlı.")

    def validate_department(self, field):
        if field.data == 0:
            raise ValidationError("Lütfen bir departman seçiniz.")
