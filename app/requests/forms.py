"""Talep (InventoryRequest) formları."""

from flask_wtf import FlaskForm
from wtforms import IntegerField, SelectField, TextAreaField, SubmitField
from wtforms.validators import DataRequired, NumberRange, Optional


class CreateRequestForm(FlaskForm):
    """Yeni talep oluşturma formu."""

    item_id = SelectField(
        "Envanter Kalemi",
        coerce=int,
        validators=[DataRequired(message="Bir envanter kalemi seçiniz.")],
    )
    quantity = IntegerField(
        "Miktar",
        validators=[
            DataRequired(message="Miktar gereklidir."),
            NumberRange(min=1, message="Miktar en az 1 olmalıdır."),
        ],
        render_kw={"placeholder": "Talep edilen adet", "min": "1"},
    )
    request_note = TextAreaField(
        "Talep Notu",
        validators=[Optional()],
        render_kw={"placeholder": "Talebin sebebini açıklayın (opsiyonel)", "rows": 3},
    )
    submit = SubmitField("Talep Oluştur")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from app.models.inventory_item import InventoryItem

        items = InventoryItem.query.order_by(InventoryItem.name).all()
        self.item_id.choices = [(0, "-- Ürün Seçiniz --")] + [
            (i.id, f"{i.name} (Stok: {i.quantity})") for i in items
        ]

    def validate_item_id(self, field):
        from wtforms.validators import ValidationError

        if field.data == 0:
            raise ValidationError("Lütfen bir envanter kalemi seçiniz.")


class ManagerNoteForm(FlaskForm):
    """Yönetici not formu — onay/red işlemlerinde kullanılır."""

    manager_note = TextAreaField(
        "Yönetici Notu",
        validators=[Optional()],
        render_kw={"placeholder": "Açıklama ekleyin (opsiyonel)", "rows": 2},
    )
    submit = SubmitField("Onayla")


class RejectForm(FlaskForm):
    """Talep reddetme formu — not alanı zorunludur."""

    manager_note = TextAreaField(
        "Red Gerekçesi",
        validators=[DataRequired(message="Reddetme gerekçesi zorunludur.")],
        render_kw={"placeholder": "Red nedenini açıklayın", "rows": 3},
    )
    submit = SubmitField("Reddet")
