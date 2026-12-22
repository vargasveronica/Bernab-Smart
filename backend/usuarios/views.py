from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from rest_framework import serializers
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from rest_framework.authtoken.models import Token
from rest_framework import status
from .models import Perfil
from academico.models import Docente, Asignatura

class LoginView(APIView):
    permission_classes = []

    def post(self, request):
        username = request.data.get("username", "").strip()
        password = request.data.get("password", "")
        usuario = authenticate(username=username, password=password)

        if not usuario:
            return Response(
                {"error": "Usuario o contraseña incorrectos."},
                status=status.HTTP_400_BAD_REQUEST
            )

        perfil, _ = Perfil.objects.get_or_create(
            usuario=usuario,
            defaults={"rol": "ADMINISTRADOR" if usuario.is_staff else "DOCENTE"}
        )

        if not usuario.is_active or not perfil.activo:
            return Response({"error": "La cuenta está desactivada."}, status=403)

        token, _ = Token.objects.get_or_create(user=usuario)
        return Response({
            "token": token.key,
            "usuario": usuario.username,
            "nombre": usuario.get_full_name() or usuario.username,
            "rol": perfil.rol,
            "es_administrador": usuario.is_staff,
        })

class MiPerfilView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        perfil, _ = Perfil.objects.get_or_create(
            usuario=request.user,
            defaults={"rol": "ADMINISTRADOR" if request.user.is_staff else "DOCENTE"}
        )
        return Response({
            "usuario": request.user.username,
            "nombre": request.user.get_full_name() or request.user.username,
            "correo": request.user.email,
            "rol": perfil.rol,
            "es_administrador": request.user.is_staff,
            "docente_id": perfil.docente_id,
        })

class CrearDocenteView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        docentes = Docente.objects.prefetch_related("asignaturas").all()
        return Response([
            {
                "id": d.id,
                "nombres": d.nombres,
                "apellidos": d.apellidos,
                "correo": d.correo,
                "telefono": d.telefono,
                "usuario": getattr(
                    getattr(d, "perfil", None), "usuario", None
                ).username if hasattr(d, "perfil") else None,
                "asignaturas": list(d.asignaturas.values("id", "nombre")),
            }
            for d in docentes
        ])

    def post(self, request):
        datos = request.data
        nombres = str(datos.get("nombres", "")).strip()
        apellidos = str(datos.get("apellidos", "")).strip()
        username = str(datos.get("username", "")).strip()
        password = str(datos.get("password", ""))

        if not all([nombres, apellidos, username, password]):
            return Response(
                {"error": "Completa nombres, apellidos, usuario y contraseña."},
                status=400
            )

        if User.objects.filter(username=username).exists():
            return Response({"error": "Ese nombre de usuario ya existe."}, status=400)

        if len(password) < 8:
            return Response(
                {"error": "La contraseña debe tener al menos 8 caracteres."},
                status=400
            )

        docente = Docente.objects.create(
            nombres=nombres,
            apellidos=apellidos,
            cedula=datos.get("cedula") or None,
            correo=datos.get("correo", ""),
            telefono=datos.get("telefono", ""),
        )

        try:
            usuario = User.objects.create_user(
                username=username,
                password=password,
                email=datos.get("correo", ""),
                first_name=nombres,
                last_name=apellidos,
            )
            Perfil.objects.create(
                usuario=usuario,
                rol="DOCENTE",
                docente=docente,
            )

            ids = datos.get("asignaturas", [])
            if ids:
                docente.asignaturas.set(Asignatura.objects.filter(id__in=ids))

        except Exception:
            docente.delete()
            raise

        return Response({
            "mensaje": "Docente y cuenta creados correctamente.",
            "docente_id": docente.id,
            "usuario": username,
        }, status=201)

class CambiarPasswordView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        actual = request.data.get("actual", "")
        nueva = request.data.get("nueva", "")

        if not request.user.check_password(actual):
            return Response({"error": "La contraseña actual no es correcta."}, status=400)

        if len(nueva) < 8:
            return Response({"error": "La nueva contraseña debe tener al menos 8 caracteres."}, status=400)

        request.user.set_password(nueva)
        request.user.save()
        Token.objects.filter(user=request.user).delete()
        return Response({"mensaje": "Contraseña actualizada. Inicia sesión nuevamente."})
