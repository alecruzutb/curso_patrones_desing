import json
import os
import tempfile
import threading
from contextlib import contextmanager


class JsonDatabase:
    """Unico punto de lectura y escritura del archivo JSON."""

    def __init__(self, path):
        self.path = path
        self._lock = threading.RLock()

    def read(self):
        with self._lock:
            with open(self.path, 'r', encoding='utf-8') as file:
                return json.load(file)

    @contextmanager
    def transaction(self):
        """Entrega los datos y los guarda solo si el bloque termina sin errores."""
        with self._lock:
            data = self.read()
            yield data
            self._write(data)

    def _write(self, data):
        # Se escribe en un temporal y luego se reemplaza: el archivo nunca queda a medias.
        directory = os.path.dirname(os.path.abspath(self.path))
        descriptor, temporary = tempfile.mkstemp(dir=directory, suffix='.tmp')
        try:
            with os.fdopen(descriptor, 'w', encoding='utf-8') as file:
                json.dump(data, file, indent=4)
            os.replace(temporary, self.path)
        finally:
            if os.path.exists(temporary):
                os.remove(temporary)
