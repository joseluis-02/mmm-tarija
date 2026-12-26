
MAX_ANNOUNCEMENT_LENGTH = 100


def truncate_announcement(
    title: str,
    max_length: int = MAX_ANNOUNCEMENT_LENGTH,
) -> str:
    """Limita la longitud del título de un aviso sin cortar palabras."""

    title = " ".join(title.split())

    if max_length < 2:
        raise ValueError("La longitud mínima debe ser de 2 caracteres.")

    if len(title) <= max_length:
        return title

    truncated_title = title[: max_length - 1].rsplit(" ", 1)[0]

    if not truncated_title:
        truncated_title = title[: max_length - 1]

    return f"{truncated_title.rstrip()}…"
