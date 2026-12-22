from rest_framework import serializers
from .models import (
    Curso, Asignatura, Estudiante, Docente,
    Calificacion, Asistencia, Horario, AsignacionDocente
)


class CursoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Curso
        fields = "__all__"


class AsignaturaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Asignatura
        fields = "__all__"


class EstudianteSerializer(serializers.ModelSerializer):
    curso_nombre = serializers.StringRelatedField(source="curso", read_only=True)

    class Meta:
        model = Estudiante
        fields = "__all__"


class DocenteSerializer(serializers.ModelSerializer):
    asignaturas_nombre = serializers.StringRelatedField(
        source="asignaturas",
        many=True,
        read_only=True
    )

    class Meta:
        model = Docente
        fields = "__all__"


class AsignacionDocenteSerializer(serializers.ModelSerializer):
    docente_nombre = serializers.StringRelatedField(
        source="docente",
        read_only=True
    )
    curso_nombre = serializers.StringRelatedField(
        source="curso",
        read_only=True
    )
    asignatura_nombre = serializers.StringRelatedField(
        source="asignatura",
        read_only=True
    )

    class Meta:
        model = AsignacionDocente
        fields = "__all__"


class CalificacionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Calificacion
        fields = "__all__"

    def validate(self, attrs):
        request = self.context.get("request")

        if not request or not request.user.is_authenticated:
            raise serializers.ValidationError(
                "Debes iniciar sesión."
            )

        if request.user.is_staff:
            return attrs

        try:
            perfil = request.user.perfil
            docente = perfil.docente

            if perfil.rol != "DOCENTE" or not perfil.activo or not docente.activo:
                raise serializers.ValidationError(
                    "Tu cuenta docente no está activa."
                )
        except Exception:
            raise serializers.ValidationError(
                "No tienes un perfil docente válido."
            )

        estudiante = attrs.get(
            "estudiante",
            self.instance.estudiante if self.instance else None
        )
        asignatura = attrs.get(
            "asignatura",
            self.instance.asignatura if self.instance else None
        )

        if not estudiante or not estudiante.curso or not asignatura:
            raise serializers.ValidationError(
                "El estudiante debe tener un curso y una asignatura válida."
            )

        autorizada = AsignacionDocente.objects.filter(
            docente=docente,
            curso=estudiante.curso,
            asignatura=asignatura,
            activo=True
        ).exists()

        if not autorizada:
            raise serializers.ValidationError(
                "No tienes asignada esta materia en el curso del estudiante."
            )

        return attrs


class AsistenciaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Asistencia
        fields = "__all__"

    def validate(self, attrs):
        request = self.context.get("request")

        if not request or not request.user.is_authenticated:
            raise serializers.ValidationError(
                "Debes iniciar sesión."
            )

        if request.user.is_staff:
            return attrs

        try:
            perfil = request.user.perfil
            docente = perfil.docente

            if perfil.rol != "DOCENTE" or not perfil.activo or not docente.activo:
                raise serializers.ValidationError(
                    "Tu cuenta docente no está activa."
                )
        except Exception:
            raise serializers.ValidationError(
                "No tienes un perfil docente válido."
            )

        estudiante = attrs.get(
            "estudiante",
            self.instance.estudiante if self.instance else None
        )

        if not estudiante or not estudiante.curso:
            raise serializers.ValidationError(
                "El estudiante debe pertenecer a un curso."
            )

        autorizada = AsignacionDocente.objects.filter(
            docente=docente,
            curso=estudiante.curso,
            activo=True
        ).exists()

        if not autorizada:
            raise serializers.ValidationError(
                "No tienes acceso al curso de este estudiante."
            )

        return attrs


class HorarioSerializer(serializers.ModelSerializer):
    curso_nombre = serializers.StringRelatedField(
        source="curso",
        read_only=True
    )
    asignatura_nombre = serializers.StringRelatedField(
        source="asignatura",
        read_only=True
    )

    class Meta:
        model = Horario
        fields = "__all__"
