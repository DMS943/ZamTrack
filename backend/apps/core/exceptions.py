"""
Custom exception handling for ZamTrack API.
"""
from rest_framework.response import Response
from rest_framework import status
from rest_framework.views import exception_handler as drf_exception_handler


class ZamTrackException(Exception):
    """Base exception for ZamTrack."""
    pass


class InvalidStatusTransition(ZamTrackException):
    """Raised when an invalid shipment status transition is attempted."""
    pass


class UnauthorizedAccess(ZamTrackException):
    """Raised when a user attempts unauthorized access."""
    pass


def custom_exception_handler(exc, context):
    """
    Custom exception handler that returns consistent error responses.
    """
    response = drf_exception_handler(exc, context)
    
    if response is None:
        # Handle ZamTrack-specific exceptions
        if isinstance(exc, InvalidStatusTransition):
            return Response(
                {
                    'error': 'invalid_status_transition',
                    'detail': str(exc),
                },
                status=status.HTTP_400_BAD_REQUEST,
            )
        elif isinstance(exc, UnauthorizedAccess):
            return Response(
                {
                    'error': 'unauthorized_access',
                    'detail': str(exc),
                },
                status=status.HTTP_403_FORBIDDEN,
            )
        else:
            # Re-raise unhandled exceptions
            raise
    
    # Format error response
    if response.data and isinstance(response.data, dict):
        response.data = {
            'error': response.status_code,
            'details': response.data,
        }
    
    return response
