from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, IntegerField, SelectField, SubmitField
from wtforms.validators import DataRequired, NumberRange

class InventoryItemForm(FlaskForm):
    """Yeni envanter kalemi (ürün) ekleme formu."""
    name = StringField("Ürün Adı", validators=[DataRequired(message="Ürün adı zorunludur.")])
    description = TextAreaField("Açıklama")
    category_id = SelectField("Kategori", coerce=int, validators=[DataRequired(message="Lütfen bir kategori seçin.")])
    quantity = IntegerField("Başlangıç Stoğu", default=0, validators=[NumberRange(min=0, message="Stok negatif olamaz.")])
    critical_stock_level = IntegerField("Kritik Stok Seviyesi", default=0, validators=[NumberRange(min=0, message="Kritik seviye negatif olamaz.")])
    location = StringField("Konum (Depo/Raf vb.)")
    submit = SubmitField("Ürünü Kaydet")
