from django.urls import path
from rest_framework.authtoken.views import obtain_auth_token
from .views import LoginView, MiPerfilView, CrearDocenteView, CambiarPasswordView

urlpatterns = [
    path("login/", LoginView.as_view(), name="login"),
    path("perfil/", MiPerfilView.as_view(), name="perfil"),
    path("docentes/", CrearDocenteView.as_view(), name="crear-docente"),
    path("cambiar-password/", CambiarPasswordView.as_view(), name="cambiar-password"),
]
