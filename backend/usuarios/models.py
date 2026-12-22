from django.db import models
from django.contrib.auth.models import User
from academico.models import Docente

class Perfil(models.Model):
    ROLES = [
        ("ADMINISTRADOR", "Administrador"),
        ("DOCENTE", "Docente"),
        ("REPRESENTANTE", "Representante"),
        ("ESTUDIANTE", "Estudiante"),
    ]
    usuario = models.OneToOneField(User, on_delete=models.CASCADE, related_name="perfil")
    rol = models.CharField(max_length=20, choices=ROLES, default="DOCENTE")
    docente = models.OneToOneField(
        Docente, on_delete=models.SET_NULL,
        null=True, blank=True, related_name="perfil"
    )
    activo = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.usuario.username} - {self.rol}"
