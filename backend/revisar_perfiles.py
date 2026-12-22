from usuarios.models import Perfil
from django.apps import apps

print("\n===== PERFILES Y RELACIONES =====")

for p in Perfil.objects.select_related("usuario", "docente").all():
    print("\nUsuario:", p.usuario.username)
    print("Rol:", p.rol)
    print("Activo:", p.activo)
    print("Docente relacionado:", p.docente_id)

print("\n===== DOCENTES =====")
for d in apps.get_model("academico", "Docente").objects.all():
    print(d.pk, d)

print("\n===== CURSOS =====")
for c in apps.get_model("academico", "Curso").objects.all():
    print(c.pk, c)

print("\n===== ASIGNATURAS =====")
for a in apps.get_model("academico", "Asignatura").objects.all():
    print(a.pk, a)

print("\n===== FIN =====")