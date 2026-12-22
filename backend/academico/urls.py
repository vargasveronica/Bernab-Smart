from rest_framework.routers import DefaultRouter
from django.urls import path, include

from .views import (
    estado_api,
    CursoViewSet,
    AsignaturaViewSet,
    EstudianteViewSet,
    DocenteViewSet,
    CalificacionViewSet,
    AsistenciaViewSet,
    HorarioViewSet,
    AsignacionDocenteViewSet,
)

router = DefaultRouter()

router.register("cursos", CursoViewSet, basename="curso")
router.register("asignaturas", AsignaturaViewSet, basename="asignatura")
router.register("estudiantes", EstudianteViewSet, basename="estudiante")
router.register("docentes", DocenteViewSet, basename="docente")
router.register("calificaciones", CalificacionViewSet, basename="calificacion")
router.register("asistencias", AsistenciaViewSet, basename="asistencia")
router.register("horarios", HorarioViewSet, basename="horario")
router.register(
    "asignaciones-docentes",
    AsignacionDocenteViewSet,
    basename="asignacion-docente",
)

urlpatterns = [
    path("", estado_api),
    path("", include(router.urls)),
]
