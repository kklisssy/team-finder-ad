from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as DjangoUserAdmin


from .forms import RegistrationForm
from .models import User

@admin.register(User)
class UserAdmin(DjangoUserAdmin):
    add_form = RegistrationForm
    list_display = ("email", "name", "surname", "is_staff", "is_active")
    search_fields = ("email", "name", "surname")
    ordering = ("email",)
    readonly_fields = ("last_login",)
    fieldsets = (
        (None, {"fields": ("email", "password")}),
        (
            "Профиль",
            {"fields": ("name", "surname", "avatar", "phone", "github_url", "about", "favorites")},
        ),
        (
            "Права доступа",
            {"fields": ("is_active", "is_staff", "is_superuser", "groups", "user_permissions")},
        ),
        ("Вход", {"fields": ("last_login",)}),
    )
    add_fieldsets = (
        (None, {"fields": ("email", "name", "surname", "password1", "password2")}),
    )
