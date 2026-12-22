from pathlib import Path

ruta = Path("academico/models.py")
contenido = ruta.read_text(encoding="utf-8")

contenido = contenido.replace(
    'nombre = models.CharField(max_length=80, unique=True)',
    'nombre = models.CharField(max_length=80)',
    1
)

anterior = '''    class Meta:
        ordering = ["nombre"]

    def __str__(self):
        return f"{self.nombre} {self.paralelo}".strip()
'''

nuevo = '''    class Meta:
        ordering = ["nombre", "paralelo"]
        constraints = [
            models.UniqueConstraint(
                fields=["nombre", "paralelo"],
                name="curso_unico_por_grado_y_paralelo"
            )
        ]

    def __str__(self):
        return f"{self.nombre} {self.paralelo}".strip()
'''

if nuevo not in contenido:
    if anterior not in contenido:
        raise SystemExit("No se encontró la estructura esperada de Curso. No se modificó el archivo.")
    contenido = contenido.replace(anterior, nuevo, 1)

ruta.write_text(contenido, encoding="utf-8")
print("Modelo Curso actualizado correctamente.")
