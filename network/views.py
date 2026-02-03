from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import permissions, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import NetworkNode
from .serializers import NetworkNodeDetailSerializer, NetworkNodeListSerializer


class IsActiveUser(permissions.BasePermission):
    """
    Разрешение: только активные пользователи (is_active=True)
    """

    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and request.user.is_active


class NetworkNodeViewSet(viewsets.ModelViewSet):
    """
    API для узлов сети (NetworkNode)
    """

    queryset = NetworkNode.objects.all()
    permission_classes = [permissions.IsAuthenticated]

    filter_backends = [DjangoFilterBackend]
    filterset_fields = ["country", "city"]

    def get_serializer_class(self):
        """
        Разные сериализаторы для списка и для одного объекта
        """
        if self.action in ["list", "create"]:
            return NetworkNodeListSerializer
        return NetworkNodeDetailSerializer

    def get_queryset(self):
        """
        Дополнительная сортировка по умолчанию
        """
        return super().get_queryset().order_by("name")

    def perform_update(self, serializer):
        if "debt" in serializer.validated_data:
            serializer.validated_data.pop("debt")
        super().perform_update(serializer)

    @action(detail=True, methods=["get"], url_path="level")
    def get_level(self, request, pk=None):
        node = self.get_object()
        return Response({"level": node.get_level()})
