from functools import wraps
from django.shortcuts import redirect
from django.core.exceptions import PermissionDenied


def role_required(role):
    def decorator(view_func):
        @wraps(view_func)
        def _wrapped(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect('login')
            # superusers bypass role checks
            if getattr(request.user, 'is_superuser', False):
                return view_func(request, *args, **kwargs)
            if getattr(request.user, 'role', None) != role:
                raise PermissionDenied
            return view_func(request, *args, **kwargs)
        return _wrapped
    return decorator


resident_required = role_required('resident')
admin_required = role_required('admin')
security_required = role_required('security')
