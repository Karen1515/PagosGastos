from django.contrib.auth.decorators import user_passes_test
from django.core.exceptions import PermissionDenied
from functools import wraps


def group_required(*group_names):
    """
    Decorador que verifica si el usuario pertenece a alguno de los grupos especificados.
    Uso: @group_required('Administrador', 'Supervisor')
    """
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            if not request.user.is_authenticated:
                from django.shortcuts import redirect
                from django.conf import settings
                return redirect(settings.LOGIN_URL)

            if request.user.is_superuser:
                return view_func(request, *args, **kwargs)

            user_groups = set(request.user.groups.values_list('name', flat=True))
            required_groups = set(group_names)

            if user_groups & required_groups:
                return view_func(request, *args, **kwargs)
            else:
                raise PermissionDenied("No tienes permisos para acceder a esta página.")

        return wrapper
    return decorator


def is_empleado(user):
    """Verifica si el usuario es empleado"""
    return user.groups.filter(name='Empleado').exists() or user.is_superuser


def is_supervisor(user):
    """Verifica si el usuario es supervisor"""
    return user.groups.filter(name='Supervisor').exists() or user.is_superuser


def is_administrador(user):
    """Verifica si el usuario es administrador"""
    return user.groups.filter(name='Administrador').exists() or user.is_superuser


empleado_required = user_passes_test(is_empleado, login_url='login')
supervisor_required = user_passes_test(is_supervisor, login_url='login')
administrador_required = user_passes_test(is_administrador, login_url='login')
