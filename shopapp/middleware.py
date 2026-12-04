from django.http import HttpRequest, HttpResponse
import time


class ThrottlingMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response
        self.requests = {}
        self.time_limit = 2

    def __call__(self, request: HttpRequest):
        ip = request.META.get("REMOTE_ADDR")
        current_time = time.time()
        last_request = self.requests.get(ip)

        if last_request is not None:
            if current_time - last_request < self.time_limit:
                return HttpResponse("Too Many Requests",
                                    status=429)

        self.requests[ip] = current_time
        response = self.get_response(request)
        return response
