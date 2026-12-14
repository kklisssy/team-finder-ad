from django.db import models


PAGE_SIZE = 12

USER_NAME_MAX_LENGTH = 124
USER_PHONE_MAX_LENGTH = 12
USER_ABOUT_MAX_LENGTH = 256

AVATAR_BACKGROUND_COLORS = ("#d5e4f2", "#e0ead8", "#f0e2d4", "#e7dff0")
AVATAR_SIZE = 192
AVATAR_FONT_SIZE = 96

PROJECT_NAME_MAX_LENGTH = 200


class ProjectStatus(models.TextChoices):
    OPEN = "open", "Открыт"
    CLOSED = "closed", "Закрыт"


PROJECT_STATUS_MAX_LENGTH = max(len(value) for value in ProjectStatus.values)
