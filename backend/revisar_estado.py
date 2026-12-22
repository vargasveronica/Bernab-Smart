from django.apps import apps
from django.contrib.auth.models import User

print("\n========== BERNAB? SMART ==========")

print("\n--- USUARIOS REGISTRADOS ---")
for u in User.objects.all():
    print(
        u.username,
        "| Activo:", u.is_active,
        "| Administrador:", u.is_staff
    )

print("\n--- MODELOS Y REGISTROS ---")
for modelo in apps.get_models():
    try:
        cantidad = modelo.objects.count()
        print(modelo.__name__, ":", cantidad)
    except Exception as e:
        print(modelo.__name__, "ERROR:", e)

print("\n========== FIN DEL INFORME ==========")
