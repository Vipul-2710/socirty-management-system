from django.contrib.auth.decorators import user_passes_test
from django.shortcuts import redirect


def role_required(role):
    def check(user):
        if not user.is_authenticated:
            return False
        # Simple role detection: group name match or superuser
        if user.is_superuser:
            return True
        return user.groups.filter(name__iexact=role).exists()

    return user_passes_test(check, login_url='/login/')
