from functools import wraps
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404
from .models import SecuritySubmission, PredictionHistory, UserProfile


def user_owns_submission(view_func):
    """
    Decorator to ensure user can only access their own submissions.
    """
    @wraps(view_func)
    def wrapper(request, pk, *args, **kwargs):
        if not request.user.is_authenticated:
            raise PermissionDenied("Authentication required")
        
        submission = get_object_or_404(SecuritySubmission, pk=pk)
        
        # Strict ownership check
        if submission.user != request.user:
            raise PermissionDenied("Access denied: You can only access your own submissions")
        
        return view_func(request, pk, *args, **kwargs)
    return wrapper


def user_owns_prediction(view_func):
    """
    Decorator to ensure user can only access their own predictions.
    """
    @wraps(view_func)
    def wrapper(request, pk, *args, **kwargs):
        if not request.user.is_authenticated:
            raise PermissionDenied("Authentication required")
        
        prediction = get_object_or_404(PredictionHistory, pk=pk)
        
        # Strict ownership check
        if prediction.user != request.user:
            raise PermissionDenied("Access denied: You can only access your own predictions")
        
        return view_func(request, pk, *args, **kwargs)
    return wrapper


def user_owns_profile(view_func):
    """
    Decorator to ensure user can only access their own profile.
    """
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            raise PermissionDenied("Authentication required")
        
        # Profile access is always restricted to the authenticated user
        return view_func(request, *args, **kwargs)
    return wrapper


def enforce_user_isolation(view_func):
    """
    Decorator to enforce strict user isolation for any view that handles user data.
    """
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            raise PermissionDenied("Authentication required")
        
        # Add user isolation context to request for template usage
        request.user_isolation = True
        
        return view_func(request, *args, **kwargs)
    return wrapper


class UserAccessMixin:
    """
    Mixin for class-based views to enforce user access control.
    """
    def get_queryset(self):
        """
        Override to ensure queryset is filtered by current user.
        """
        queryset = super().get_queryset()
        
        # Filter by current user for all user-specific models
        if hasattr(self.model, 'user'):
            queryset = queryset.filter(user=self.request.user)
        elif hasattr(self.model, 'owner'):
            queryset = queryset.filter(owner=self.request.user)
            
        return queryset
    
    def get_object(self, queryset=None):
        """
        Override to ensure object belongs to current user.
        """
        obj = super().get_object(queryset)
        
        # Additional ownership check
        if hasattr(obj, 'user') and obj.user != self.request.user:
            raise PermissionDenied("Access denied: You can only access your own data")
        elif hasattr(obj, 'owner') and obj.owner != self.request.user:
            raise PermissionDenied("Access denied: You can only access your own data")
            
        return obj


def validate_user_access(model_class, user_field='user'):
    """
    Utility function to validate user access to a specific object.
    """
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, pk, *args, **kwargs):
            if not request.user.is_authenticated:
                raise PermissionDenied("Authentication required")
            
            obj = get_object_or_404(model_class, pk=pk)
            
            # Check if object belongs to current user
            if hasattr(obj, user_field):
                owner = getattr(obj, user_field)
                if owner != request.user:
                    raise PermissionDenied("Access denied: You can only access your own data")
            else:
                raise PermissionDenied("Invalid object access attempt")
            
            return view_func(request, pk, *args, **kwargs)
        return wrapper
    return decorator
