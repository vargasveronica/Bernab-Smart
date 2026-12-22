from django.db.models import F
from rest_framework import viewsets
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework.permissions import IsAdminUser, SAFE_METHODS

from .models import (
    Curso, Asignatura, Estudiante, Docente,
    Calificacion, Asistencia, Horario, AsignacionDocente
)
from .serializers import (
    CursoSerializer, AsignaturaSerializer, EstudianteSerializer,
    DocenteSerializer, CalificacionSerializer,
    AsistenciaSerializer, HorarioSerializer,
    AsignacionDocenteSerializer
)
from .permissions import EsAdministradorODocente


def obtener_docente(usuario):
    try:
        perfil = usuario.perfil

        if (
            perfil.activo
            and perfil.rol == "DOCENTE"
            and perfil.docente
            and perfil.docente.activo
        ):
            return perfil.docente
    except Exception:
        pass

    return None


class VistaAcademicaBase(viewsets.ModelViewSet):
    permission_classes = [EsAdministradorODocente]

    def es_administrador(self):
        return self.request.user.is_staff

    def permitir_solo_lectura_a_docente(self):
        if self.es_administrador():
            return [IsAdminUser()]

        if self.request.method in SAFE_METHODS:
            return [EsAdministradorODocente()]

        return [IsAdminUser()]


class CursoViewSet(VistaAcademicaBase):
    serializer_class = CursoSerializer

    def get_permissions(self):
        return self.permitir_solo_lectura_a_docente()

    def get_queryset(self):
        if self.es_administrador():
            return Curso.objects.all()

        docente = obtener_docente(self.request.user)

        if not docente:
            return Curso.objects.none()

        return Curso.objects.filter(
            asignaciones_docentes__docente=docente,
            asignaciones_docentes__activo=True
        ).distinct()


class AsignaturaViewSet(VistaAcademicaBase):
    serializer_class = AsignaturaSerializer

    def get_permissions(self):
        return self.permitir_solo_lectura_a_docente()

    def get_queryset(self):
        if self.es_administrador():
            return Asignatura.objects.all()

        docente = obtener_docente(self.request.user)

        if not docente:
            return Asignatura.objects.none()

        return Asignatura.objects.filter(
            asignaciones_docentes__docente=docente,
            asignaciones_docentes__activo=True
        ).distinct()


class EstudianteViewSet(VistaAcademicaBase):
    serializer_class = EstudianteSerializer

    def get_permissions(self):
        return self.permitir_solo_lectura_a_docente()

    def get_queryset(self):
        if self.es_administrador():
            return Estudiante.objects.select_related("curso").all()

        docente = obtener_docente(self.request.user)

        if not docente:
            return Estudiante.objects.none()

        return Estudiante.objects.select_related("curso").filter(
            curso__asignaciones_docentes__docente=docente,
            curso__asignaciones_docentes__activo=True
        ).distinct()


class DocenteViewSet(viewsets.ModelViewSet):
    queryset = Docente.objects.prefetch_related("asignaturas").all()
    serializer_class = DocenteSerializer
    permission_classes = [IsAdminUser]


class AsignacionDocenteViewSet(viewsets.ModelViewSet):
    queryset = AsignacionDocente.objects.select_related(
        "docente", "curso", "asignatura"
    ).all()
    serializer_class = AsignacionDocenteSerializer
    permission_classes = [IsAdminUser]


class CalificacionViewSet(VistaAcademicaBase):
    serializer_class = CalificacionSerializer

    def get_queryset(self):
        base = Calificacion.objects.select_related(
            "estudiante", "estudiante__curso", "asignatura"
        )

        if self.es_administrador():
            return base.all()

        docente = obtener_docente(self.request.user)

        if not docente:
            return base.none()

        return base.filter(
            estudiante__curso__asignaciones_docentes__docente=docente,
            estudiante__curso__asignaciones_docentes__asignatura=F("asignatura"),
            estudiante__curso__asignaciones_docentes__activo=True
        ).distinct()


class AsistenciaViewSet(VistaAcademicaBase):
    serializer_class = AsistenciaSerializer

    def get_queryset(self):
        base = Asistencia.objects.select_related(
            "estudiante", "estudiante__curso"
        )

        if self.es_administrador():
            return base.all()

        docente = obtener_docente(self.request.user)

        if not docente:
            return base.none()

        return base.filter(
            estudiante__curso__asignaciones_docentes__docente=docente,
            estudiante__curso__asignaciones_docentes__activo=True
        ).distinct()


class HorarioViewSet(VistaAcademicaBase):
    serializer_class = HorarioSerializer

    def get_queryset(self):
        base = Horario.objects.select_related(
            "curso", "asignatura"
        )

        if self.es_administrador():
            return base.all()

        docente = obtener_docente(self.request.user)

        if not docente:
            return base.none()

        return base.filter(
            curso__asignaciones_docentes__docente=docente,
            curso__asignaciones_docentes__asignatura=F("asignatura"),
            curso__asignaciones_docentes__activo=True
        ).distinct()


@api_view(["GET"])
def estado_api(request):
    return Response({
        "sistema": "BERNABÉ SMART",
        "estado": "activo",
        "mensaje": "API académica funcionando correctamente",
        "modulos": [
            "estudiantes", "docentes", "cursos", "asignaturas",
            "calificaciones", "asistencia", "horarios",
            "asignaciones-docentes"
        ]
    })
