from django.conf import settings
from django.db import models
from django.urls import reverse


class Project(models.Model):
    name = models.CharField("Название проекта", max_length=200)
    description = models.TextField("Описание", blank=True)
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="owned_projects",
        verbose_name="Автор проекта",
    )
    created_at = models.DateTimeField("Дата создания", auto_now_add=True)
    github_url = models.URLField("Ссылка на GitHub", blank=True)
    status = models.CharField(
        "Статус",
        max_length=6,
        choices=[("open", "Open"), ("closed", "Closed")],
        default="open",
    )
    participants = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        related_name="participated_projects",
        verbose_name="Участники проекта",
        blank=True,
    )

    class Meta:
        verbose_name = "проект"
        verbose_name_plural = "Проекты"

    def get_absolute_url(self):
        return reverse("projects:detail", kwargs={"pk": self.pk})

    def __str__(self):
        return self.name
