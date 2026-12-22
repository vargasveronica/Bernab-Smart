from rest_framework.permissions import BasePermission


class EsAdministradorODocente(BasePermission):
    """
    Permite el acceso al administrador y a docentes activos
    con un perfil y un docente asociados.
    """

    def has_permission(self, request, view):
        user = request.user

        if not user or not user.is_authenticated:
            return False

        if user.is_staff:
            return True

        try:
            perfil = user.perfil
            return (
                perfil.activo
                and perfil.rol == "DOCENTE"
                and perfil.docente is not None
                and perfil.docente.activo
            )
        except Exception:
            return False
