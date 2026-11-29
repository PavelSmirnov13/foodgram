from rest_framework.pagination import LimitOffsetPagination


class CustomPagination(LimitOffsetPagination):
    """Пагинация, которая понимает и page, и limit/offset."""

    def get_limit(self, request):
        page = request.query_params.get('page')
        limit = request.query_params.get('limit')
        if page and limit:
            try:
                return int(limit)
            except (ValueError, TypeError):
                pass
        return super().get_limit(request)

    def get_offset(self, request):
        page = request.query_params.get('page')
        limit = request.query_params.get('limit')
        if page and limit:
            try:
                return (int(page) - 1) * int(limit)
            except (ValueError, TypeError):
                pass
        return super().get_offset(request)
