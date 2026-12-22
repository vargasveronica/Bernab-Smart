from django.contrib import admin
from .models import (
    Curso, Asignatura, Estudiante, Docente,
    Calificacion, Asistencia, Horario
)

admin.site.register(Curso)
admin.site.register(Asignatura)
admin.site.register(Estudiante)
admin.site.register(Docente)
admin.site.register(Calificacion)
admin.site.register(Asistencia)
admin.site.register(Horario)
