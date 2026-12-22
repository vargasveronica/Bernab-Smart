from django.db import models


class Curso(models.Model):
    nombre = models.CharField(max_length=80)
    nivel = models.CharField(max_length=50, default="Educación General Básica Superior")
    paralelo = models.CharField(max_length=10, blank=True)
    periodo = models.CharField(max_length=30, default="2026-2027")
    activo = models.BooleanField(default=True)

    class Meta:
        ordering = [models.Case(models.When(nombre="8vo", then=models.Value(1)), models.When(nombre="9no", then=models.Value(2)), models.When(nombre="10mo", then=models.Value(3)), default=models.Value(4), output_field=models.IntegerField()), "paralelo"]
        constraints = [
            models.UniqueConstraint(
                fields=["nombre", "paralelo"],
                name="curso_unico_por_grado_y_paralelo"
            )
        ]

    def __str__(self):
        return f"{self.nombre} {self.paralelo}".strip()


class Asignatura(models.Model):
    nombre = models.CharField(max_length=100, unique=True)
    descripcion = models.TextField(blank=True)
    activa = models.BooleanField(default=True)

    class Meta:
        ordering = ["nombre"]

    def __str__(self):
        return self.nombre


class Estudiante(models.Model):
    ESTADOS = [
        ("ACTIVO", "Activo"),
        ("INACTIVO", "Inactivo"),
    ]

    nombres = models.CharField(max_length=100)
    apellidos = models.CharField(max_length=100)
    cedula = models.CharField(max_length=20, unique=True, blank=True, null=True)
    fecha_nacimiento = models.DateField(blank=True, null=True)
    curso = models.ForeignKey(
        Curso, on_delete=models.SET_NULL,
        null=True, blank=True, related_name="estudiantes"
    )
    correo = models.EmailField(blank=True)
    telefono = models.CharField(max_length=20, blank=True)
    direccion = models.TextField(blank=True)
    estado = models.CharField(max_length=10, choices=ESTADOS, default="ACTIVO")
    fecha_registro = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["apellidos", "nombres"]

    def __str__(self):
        return f"{self.apellidos} {self.nombres}"


class Docente(models.Model):
    nombres = models.CharField(max_length=100)
    apellidos = models.CharField(max_length=100)
    cedula = models.CharField(max_length=20, unique=True, blank=True, null=True)
    correo = models.EmailField(blank=True)
    telefono = models.CharField(max_length=20, blank=True)
    asignaturas = models.ManyToManyField(Asignatura, blank=True)
    activo = models.BooleanField(default=True)

    class Meta:
        ordering = ["apellidos", "nombres"]

    def __str__(self):
        return f"{self.apellidos} {self.nombres}"


class Calificacion(models.Model):
    estudiante = models.ForeignKey(Estudiante, on_delete=models.CASCADE, related_name="calificaciones")
    asignatura = models.ForeignKey(Asignatura, on_delete=models.CASCADE)
    periodo = models.CharField(max_length=30, default="2026-2027")
    parcial = models.CharField(max_length=30, default="Primer parcial")
    nota = models.DecimalField(max_digits=5, decimal_places=2)
    observacion = models.TextField(blank=True)
    fecha = models.DateField(auto_now_add=True)

    class Meta:
        ordering = ["-fecha"]
        constraints = [
            models.UniqueConstraint(
                fields=["estudiante", "asignatura", "periodo", "parcial"],
                name="calificacion_unica_por_parcial"
            )
        ]

    def __str__(self):
        return f"{self.estudiante} - {self.asignatura}: {self.nota}"


class Asistencia(models.Model):
    ESTADOS = [
        ("PRESENTE", "Presente"),
        ("ATRASO", "Atraso"),
        ("FALTA", "Falta"),
        ("JUSTIFICADO", "Justificado"),
    ]

    estudiante = models.ForeignKey(Estudiante, on_delete=models.CASCADE, related_name="asistencias")
    fecha = models.DateField()
    estado = models.CharField(max_length=15, choices=ESTADOS)
    observacion = models.TextField(blank=True)

    class Meta:
        ordering = ["-fecha"]
        constraints = [
            models.UniqueConstraint(
                fields=["estudiante", "fecha"],
                name="asistencia_unica_por_dia"
            )
        ]

    def __str__(self):
        return f"{self.estudiante} - {self.fecha} - {self.estado}"


class Horario(models.Model):
    curso = models.ForeignKey(Curso, on_delete=models.CASCADE, related_name="horarios")
    asignatura = models.ForeignKey(Asignatura, on_delete=models.CASCADE)
    dia = models.CharField(max_length=15)
    hora_inicio = models.TimeField()
    hora_fin = models.TimeField()
    aula = models.CharField(max_length=30, blank=True)

    class Meta:
        ordering = ["dia", "hora_inicio"]

    def __str__(self):
        return f"{self.curso} - {self.asignatura} - {self.dia}"



class AsignacionDocente(models.Model):
    docente = models.ForeignKey(
        Docente,
        on_delete=models.CASCADE,
        related_name="asignaciones"
    )
    curso = models.ForeignKey(
        Curso,
        on_delete=models.CASCADE,
        related_name="asignaciones_docentes"
    )
    asignatura = models.ForeignKey(
        Asignatura,
        on_delete=models.CASCADE,
        related_name="asignaciones_docentes"
    )
    activo = models.BooleanField(default=True)

    class Meta:
        ordering = ["curso__nombre", "curso__paralelo", "asignatura__nombre"]
        constraints = [
            models.UniqueConstraint(
                fields=["docente", "curso", "asignatura"],
                name="asignacion_docente_unica"
            )
        ]

    def __str__(self):
        return f"{self.docente} - {self.curso} - {self.asignatura}"
