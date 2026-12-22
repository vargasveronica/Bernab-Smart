from academico.models import Curso

cursos = [
    ("8vo", "A"),
    ("8vo", "B"),
    ("9no", "A"),
    ("9no", "B"),
    ("10mo", "A"),
    ("10mo", "B"),
]

for nombre, paralelo in cursos:
    Curso.objects.update_or_create(
        nombre=nombre,
        paralelo=paralelo,
        defaults={
            "nivel": "Educación General Básica Superior",
            "periodo": "2026-2027",
            "activo": True,
        }
    )

print("\n===== CURSOS DE BERNABÉ SMART =====")
for curso in Curso.objects.order_by("nombre", "paralelo"):
    print(curso.id, curso.nombre, curso.paralelo, curso.periodo)

print("\nTOTAL:", Curso.objects.count())
