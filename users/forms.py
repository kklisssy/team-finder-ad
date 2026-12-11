from django import forms
from django.contrib.auth.forms import AuthenticationForm, BaseUserCreationForm

from .models import User
from .validators import validate_phone


class RegistrationForm(BaseUserCreationForm):

    class Meta:
        model = User
        fields = ("name", "surname", "email")


class LoginForm(AuthenticationForm):
    username = forms.EmailField(label="Email")
    error_messages = {
        **AuthenticationForm.error_messages,
        "invalid_login": "Неверный имейл или пароль",
    }

    def clean_username(self):
        return User.objects.normalize_email(self.cleaned_data["username"])


class ProfileEditForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ("name", "surname", "avatar", "about", "phone", "github_url")
        widgets = {"avatar": forms.FileInput}

    def clean_phone(self):
        phone = self.cleaned_data["phone"]
        validate_phone(phone)
        
        digits = phone[-10:]
        phone = f"+7{digits}"
        
        if User.objects.filter(
            phone__in=(phone, f"8{digits}")
        ).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError(
                "Этот номер телефона уже используется.",
                code="duplicate_phone"
            )
        
        return phone
