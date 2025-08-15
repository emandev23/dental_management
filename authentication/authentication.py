from rest_framework.authentication import TokenAuthentication
from rest_framework.exceptions import AuthenticationFailed
from django.utils.translation import gettext_lazy as _


class TokenOrBearerAuthentication(TokenAuthentication):
    """
    Custom authentication class that supports both Token and Bearer Token authentication.
    
    This allows clients to use either:
    - Authorization: Token <token>
    - Authorization: Bearer <token>
    """
    
    def authenticate(self, request):
        auth = request.META.get('HTTP_AUTHORIZATION', '')
        
        if not auth:
            return None
            
        # Split the authorization header
        parts = auth.split()
        
        if len(parts) != 2:
            return None
            
        scheme, token = parts
        
        # Accept both 'Token' and 'Bearer' schemes
        if scheme.lower() not in ['token', 'bearer']:
            return None
            
        # Use the parent class to validate the token
        return self.authenticate_credentials(token)
    
    def authenticate_credentials(self, key):
        """
        Authenticate the given credentials.
        """
        try:
            token = self.get_model().objects.select_related('user').get(key=key)
        except self.get_model().DoesNotExist:
            raise AuthenticationFailed(_('Invalid token.'))
        
        if not token.user.is_active:
            raise AuthenticationFailed(_('User inactive or deleted.'))
        
        return (token.user, token)
