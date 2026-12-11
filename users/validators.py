from urllib.parse import urlsplit

from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator


validate_phone = RegexValidator(
    regex=r"\A(?:8|\+7)[0-9]{10}\Z",
    message="Введите телефон в формате 8XXXXXXXXXX или +7XXXXXXXXXX.",
)


def validate_github_url(value):
    try:
        url = urlsplit(value)
    except ValueError:
        url = None

    if (
        url is None
        or url.scheme not in ("http", "https")
        or url.hostname not in ("github.com", "www.github.com")
    ):
        raise ValidationError("Введите ссылку на GitHub.", code="invalid_github_url")
