from django.contrib.auth.base_user import AbstractBaseUser, BaseUserManager
from django.contrib.auth.models import PermissionsMixin
from django.db import models

from team_finder.constants import (
    USER_ABOUT_MAX_LENGTH,
    USER_NAME_MAX_LENGTH,
    USER_PHONE_MAX_LENGTH,
)
from team_finder.validators import validate_github_url

from .avatars import generate_avatar
from .validators import validate_phone


class UserManager(BaseUserManager):
    def create_user(self, email, name, surname, password=None, **extra_fields):
        if not email:
            raise ValueError("Поле email обязательно.")
        user = self.model(
            email=email,
            name=name,
            surname=surname,
            **extra_fields,
        )
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, name, surname, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        if not extra_fields["is_staff"] or not extra_fields["is_superuser"]:
            raise ValueError("Недостаточно прав для создания суперпользователя.")
        return self.create_user(email, name, surname, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
    email = models.EmailField("Email", unique=True)
    name = models.CharField("Имя", max_length=USER_NAME_MAX_LENGTH)
    surname = models.CharField("Фамилия", max_length=USER_NAME_MAX_LENGTH)
    avatar = models.ImageField("Аватар", upload_to="avatars/")
    phone = models.CharField(
        "Номер телефона", max_length=USER_PHONE_MAX_LENGTH, validators=[validate_phone]
    )
    github_url = models.URLField(
        "Ссылка на GitHub", blank=True, validators=[validate_github_url]
    )
    about = models.TextField("О себе", max_length=USER_ABOUT_MAX_LENGTH, blank=True)
    is_active = models.BooleanField("Активный пользователь", default=True)
    is_staff = models.BooleanField("Доступ к админке", default=False)
    favorites = models.ManyToManyField(
        "projects.Project",
        verbose_name="Избранные проекты",
        related_name="interested_users",
        blank=True,
    )

    objects = UserManager()

    USERNAME_FIELD = "email"
    # дополнительные поля для createsuperuser
    REQUIRED_FIELDS = ["name", "surname"]

    class Meta:
        verbose_name = "пользователь"
        verbose_name_plural = "Пользователи"
        ordering = ("-id",)
        constraints = [
            models.UniqueConstraint(
                fields=["phone"],
                condition=~models.Q(phone=""),
                name="users_unique_nonempty_phone",
            ),
        ]

    def normalize_fields(self):
        self.email = User.objects.normalize_email(self.email)

        if self.phone.startswith("8"):
            self.phone = f"+7{self.phone[1:]}"

    def clean(self):
        super().clean()
        self.normalize_fields()

    def save(self, *args, **kwargs):
        self.normalize_fields()
        if self._state.adding and not self.avatar:
            self.avatar = generate_avatar(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.email
