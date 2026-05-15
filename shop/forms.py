from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.models import User
from .models import Order


class OrderForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ['full_name', 'phone', 'email', 'address', 'comment']
        widgets = {
            'full_name': forms.TextInput(attrs={'placeholder': 'Иван Иванов', 'class': 'form-input'}),
            'phone': forms.TextInput(attrs={'placeholder': '+998 90 123 45 67', 'class': 'form-input'}),
            'email': forms.EmailInput(attrs={'placeholder': 'you@example.com', 'class': 'form-input'}),
            'address': forms.Textarea(attrs={'placeholder': 'Город, улица, дом, квартира', 'class': 'form-input', 'rows': 3}),
            'comment': forms.Textarea(attrs={'placeholder': 'Комментарий к заказу (необязательно)', 'class': 'form-input', 'rows': 2}),
        }


class CartAddForm(forms.Form):
    quantity = forms.IntegerField(min_value=1, max_value=99, initial=1)
    override = forms.BooleanField(required=False, initial=False, widget=forms.HiddenInput)
    rent_days = forms.IntegerField(min_value=1, max_value=365, required=False, initial=1)

    def clean_rent_days(self):
        return self.cleaned_data.get('rent_days') or 1


TRANSLIT = {
    'а': 'a', 'б': 'b', 'в': 'v', 'г': 'g', 'д': 'd', 'е': 'e', 'ё': 'e', 'ж': 'zh',
    'з': 'z', 'и': 'i', 'й': 'y', 'к': 'k', 'л': 'l', 'м': 'm', 'н': 'n', 'о': 'o',
    'п': 'p', 'р': 'r', 'с': 's', 'т': 't', 'у': 'u', 'ф': 'f', 'х': 'h', 'ц': 'c',
    'ч': 'ch', 'ш': 'sh', 'щ': 'sch', 'ъ': '', 'ы': 'y', 'ь': '', 'э': 'e', 'ю': 'yu', 'я': 'ya',
}


def _slugify_name(text):
    return ''.join(TRANSLIT.get(ch, ch) for ch in (text or '').lower() if ch.isalnum() or ch in TRANSLIT)


class SignupForm(forms.Form):
    first_name = forms.CharField(
        required=True,
        label='Имя',
        max_length=150,
        widget=forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Иван', 'autofocus': True}),
    )
    last_name = forms.CharField(
        required=True,
        label='Фамилия',
        max_length=150,
        widget=forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Иванов'}),
    )
    password = forms.CharField(
        required=True,
        label='Пароль',
        min_length=8,
        widget=forms.PasswordInput(attrs={'class': 'form-input', 'placeholder': '••••••••'}),
        help_text='Минимум 8 символов',
    )

    def save(self):
        first = self.cleaned_data['first_name'].strip()
        last = self.cleaned_data['last_name'].strip()
        base = (_slugify_name(first) + _slugify_name(last)) or 'user'
        username = base
        suffix = 1
        while User.objects.filter(username=username).exists():
            suffix += 1
            username = f'{base}{suffix}'
        user = User(username=username, first_name=first, last_name=last)
        user.set_password(self.cleaned_data['password'])
        user.save()
        return user


class LoginForm(AuthenticationForm):
    username = forms.CharField(
        label='Имя или логин',
        widget=forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'ivanivanov', 'autofocus': True}),
    )
    password = forms.CharField(
        label='Пароль',
        widget=forms.PasswordInput(attrs={'class': 'form-input', 'placeholder': '••••••••'}),
    )

    error_messages = {
        'invalid_login': 'Неверный логин или пароль',
        'inactive': 'Этот аккаунт отключён',
    }
