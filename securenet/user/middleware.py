from django.core.exceptions import PermissionDenied
from django.utils.deprecation import MiddlewareMixin
from django.shortcuts import redirect
from django.urls import reverse


class UserIsolationMiddleware(MiddlewareMixin):
    """
    Middleware to enforce strict user isolation and prevent cross-user data access.
    """
    
    def process_request(self, request):
        """
        Check for potential cross-user access attempts.
        """
        # Only apply to authenticated users
        if not request.user.is_authenticated:
            return None
            
        # Add security headers
        response = self.get_response(request)
        if response:
            response['X-User-Isolation'] = 'active'
            response['X-Content-Type-Options'] = 'nosniff'
            response['X-Frame-Options'] = 'DENY'
            
        return response
    
    def process_view(self, request, view_func, view_args, view_kwargs):
        """
        Validate view access for potential security issues.
        """
        # Only apply to authenticated users
        if not request.user.is_authenticated:
            return None
            
        # Check for suspicious URL patterns that might indicate cross-user access attempts
        path = request.path
        
        # Block direct access to admin URLs for non-superusers
        if path.startswith('/admin/') and not request.user.is_superuser:
            raise PermissionDenied("Access to admin interface is restricted")
            
        # Validate that user ID in URL matches current user (if present)
        if 'user_id' in view_kwargs:
            user_id = view_kwargs['user_id']
            # Exempt staff and superusers from this check
            if not (request.user.is_staff or request.user.is_superuser):
                if str(user_id) != str(request.user.id):
                    raise PermissionDenied("Access denied: Invalid user access attempt")
                
        # Additional security checks for sensitive operations
        if request.method in ['POST', 'PUT', 'DELETE', 'PATCH']:
            # Validate CSRF token
            if not getattr(request, 'csrf_processing_done', False):
                raise PermissionDenied("CSRF validation failed")
                
        return None


class SecurityLoggingMiddleware(MiddlewareMixin):
    """
    Middleware to log security-relevant events for audit purposes.
    """
    
    def process_request(self, request):
        """
        Log security-relevant requests.
        """
        if request.user.is_authenticated:
            # Log sensitive endpoints access
            sensitive_endpoints = ['/profile/', '/submissions/', '/predictions/']
            
            for endpoint in sensitive_endpoints:
                if endpoint in request.path:
                    # In production, this would log to a secure audit system
                    # For now, we'll just add a debug header
                    response = self.get_response(request)
                    if response:
                        response['X-Security-Logged'] = f"User {request.user.id} accessed {request.path}"
                    return response
                    
        return None
