from services.errors import ValidationError


def required_text(value, message):
    """Devuelve el texto sin espacios sobrantes o falla si esta vacio."""
    text = (value or '').strip()
    if not text:
        raise ValidationError(message)
    return text
