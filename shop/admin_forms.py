from django import forms
from .models import Product


class MultiFileInput(forms.ClearableFileInput):
    allow_multiple_selected = True

    def __init__(self, attrs=None):
        super().__init__(attrs={**(attrs or {}), 'multiple': True})


class MultiFileField(forms.FileField):
    widget = MultiFileInput

    def clean(self, data, initial=None):
        if not data:
            return []
        if not isinstance(data, (list, tuple)):
            data = [data]
        return [super(MultiFileField, self).clean(f, initial) for f in data if f]


class ProductAdminForm(forms.ModelForm):
    new_images = MultiFileField(
        label='Загрузить фотографии',
        required=False,
        help_text='Можно выбрать сразу несколько файлов (Ctrl+клик при выборе). Первое загруженное фото станет главным.',
    )

    class Meta:
        model = Product
        fields = '__all__'
