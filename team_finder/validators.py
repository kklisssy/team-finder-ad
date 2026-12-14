from urllib.parse import urlsplit

from django.core.exceptions import ValidationError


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
