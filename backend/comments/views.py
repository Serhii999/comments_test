from rest_framework import permissions, status
from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response
from rest_framework.views import APIView

from .serializers import CommentCreateSerializer, CommentQuerySerializer, CommentSerializer
from .services.comments import ClientInfo, CommentService


class CommentPagination(PageNumberPagination):
    page_size = 25


class CommentListCreateView(APIView):
    permission_classes = (permissions.AllowAny,)
    service_class = CommentService

    def get(self, request):
        query = CommentQuerySerializer(data=request.query_params)
        query.is_valid(raise_exception=True)

        service = self.service_class()
        paginator = CommentPagination()
        roots = paginator.paginate_queryset(service.list_roots(query.validated_data["ordering"]), request, view=self)
        service.attach_replies(roots)
        return paginator.get_paginated_response(CommentSerializer(roots, many=True).data)

    def post(self, request):
        author = request.user if request.user.is_authenticated else None
        serializer = CommentCreateSerializer(data=request.data, context={"author": author})
        serializer.is_valid(raise_exception=True)
        comment = self.service_class().create(
            **serializer.validated_data,
            author=author,
            client=ClientInfo.from_request(request),
        )
        return Response(CommentSerializer(comment).data, status=status.HTTP_201_CREATED)
