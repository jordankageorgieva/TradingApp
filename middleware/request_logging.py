import logging
import time

class RequestLoggingMiddleware:

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):

        start_time = time.time()

        response = self.get_response(request)

        duration = (time.time() - start_time) * 1000

        method = request.method
        path = request.path
        user = request.user

        username = user.username if user.is_authenticated else 'anonymous'
        status_code = response.status_code

        logger = logging.getLogger(__name__)

        if status_code >= 500:
            log_level = logging.ERROR
        elif status_code >= 400:
            log_level = logging.WARNING
        else:
            log_level = logging.INFO

        logger.log(
            log_level,
            '%s %s | user=%s | status=%s | %.2fms',
            method,
            path,
            username,
            status_code,
            duration
        )

        return response