from app.regex_parser import extract_email, extract_phone


def test_extract_email():
    text = "mi correo es test@gmail.com"
    result = extract_email(text)

    assert result == "test@gmail.com"


def test_extract_email_no_email():
    text = "no hay correo aquí"
    result = extract_email(text)

    assert result is None


def test_extract_phone():
    text = "mi teléfono es +1 234-567-8900"
    result = extract_phone(text)

    assert result == "+1 234-567-8900"


def test_extract_phone_no_phone():
    text = "no hay teléfono aquí"
    result = extract_phone(text)

    assert result is None
