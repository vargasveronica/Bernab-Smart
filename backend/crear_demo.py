from django.contrib.auth.models import User
from academico.models import Docente
from usuarios.models import Perfil
from django.db import transaction

cuentas = [
    ("docente_demo", "Docente", "Demostracion", "DOCENTE", "DocenteDemo2026!"),
    ("representante_demo", "Representante", "Demostracion", "REPRESENTANTE", "Representante2026!"),
    ("estudiante_demo", "Estudiante", "Demostracion", "ESTUDIANTE", "Estudiante2026!"),
]

with transaction.atomic():
    for username, nombres, apellidos, rol, password in cuentas:
        usuario = User.objects.filter(username=username).first()
        creado = usuario is None

        if creado:
            usuario = User.objects.create_user(
                username=username,
                password=password,
                first_name=nombres,
                last_name=apellidos,
                is_active=True,
                is_staff=False,
                is_superuser=False,
            )
        elif usuario.is_staff or usuario.is_superuser:
            raise ValueError(f"{username} tiene permisos administrativos. Se detuvo el proceso.")

        perfil, _ = Perfil.objects.get_or_create(
            usuario=usuario,
            defaults={"rol": rol}
        )

        perfil.rol = rol
        perfil.activo = True

        if rol == "DOCENTE":
            docente, _ = Docente.objects.get_or_create(
                nombres=nombres,
                apellidos=apellidos,
                defaults={"correo": "docente_demo@berna.local"}
            )
            perfil.docente = docente

        perfil.save()

        print(f"{username}: {rol} - {'CREADA' if creado else 'ACTUALIZADA'}")

print("\nVERIFICACION:")
for perfil in Perfil.objects.filter(usuario__username__in=[
    "docente_demo", "representante_demo", "estudiante_demo"
]).select_related("usuario"):
    print(perfil.usuario.username, perfil.rol, perfil.activo)

