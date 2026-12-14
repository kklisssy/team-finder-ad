from django.core.validators import RegexValidator

# этот импорт используется в миграции users.0004_validate_github_url.
from team_finder.validators import validate_github_url as validate_github_url


validate_phone = RegexValidator(
    regex=r"\A(?:8|\+7)[0-9]{10}\Z",
    message="Введите телефон в формате 8XXXXXXXXXX или +7XXXXXXXXXX.",
)
