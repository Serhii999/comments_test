from django.core.validators import RegexValidator, URLValidator

USER_NAME_MAX_LENGTH = 50
HOME_PAGE_MAX_LENGTH = 500

validate_user_name = RegexValidator(
    regex=r"\A[A-Za-z0-9]+\Z",
    message="User name may contain only Latin letters and digits.",
)

validate_web_url = URLValidator(
    schemes=["http", "https"],
    message="Enter a valid URL starting with http:// or https://.",
)
