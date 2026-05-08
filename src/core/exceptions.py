import logging
from rest_framework.views import exception_handler

logger = logging.getLogger(__name__)


def custom_exception_handler(exc, context):
    response = exception_handler(exc, context)
    if response is not None:
        response.data = {
            'status_code': response.status_code,
            'errors': response.data,
        }
    else:
        logger.exception('Unhandled exception during request handling', exc_info=exc)
    return response
