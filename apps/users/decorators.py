from django.core.exceptions import PermissionDenied
from django.shortcuts import redirect
from .models import UserProfile

def role_required(roles):
    def decorator(view_func):
        def _wrapped_view(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect('users:login')
            
            # Superusers bypass all role checks
            if request.user.is_superuser:
                return view_func(request, *args, **kwargs)
            
            # Ensure profile exists (lazy creation if signal missed it)
            profile, created = UserProfile.objects.get_or_create(user=request.user)
            
            # Case-insensitive role check
            required_roles_lower = [r.lower() for r in roles]
            if profile.role.lower() in required_roles_lower:
                return view_func(request, *args, **kwargs)
            else:
                raise PermissionDenied
        return _wrapped_view
    return decorator
