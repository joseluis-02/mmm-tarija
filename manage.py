
#!/usr/bin/env python
import os
import sys
from pathlib import Path


if __name__ == "__main__":
    # Agregar src al sistema de búsqueda de módulos.
    sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "No se pudo importar Django. Verifica que esté instalado."
        ) from exc

    execute_from_command_line(sys.argv)
