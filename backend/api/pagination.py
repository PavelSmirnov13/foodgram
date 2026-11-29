from rest_framework.pagination import LimitOffsetPagination


class CustomPagination(LimitOffsetPagination):
    """Пагинация, которая понимает и page, и limit/offset."""

    def paginate_queryset(self, queryset, request, view=None):
        page = request.query_params.get('page')
        limit = request.query_params.get('limit')

        if page and limit:
            try:
                page = int(page)
                limit = int(limit)
                self.offset = (page - 1) * limit
                self.limit = limit
            except (ValueError, TypeError):
                pass

        return super().paginate_queryset(queryset, request, view)
