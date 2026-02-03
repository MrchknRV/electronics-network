from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from . import views

urlpatterns = [
    path("nodes/", views.NetworkNodeViewSet.as_view({"get": "list"}), name="node-list"),
    path("nodes/create/", views.NetworkNodeViewSet.as_view({"post": "create"}), name="node-create"),
    path(
        "nodes/<int:pk>/",
        views.NetworkNodeViewSet.as_view(
            {
                "get": "retrieve",
            }
        ),
        name="node-detail",
    ),
    path("nodes/<int:pk>/", views.NetworkNodeViewSet.as_view({"get": "retrieve"}), name="node-detail"),
    path("nodes/<int:pk>/update/", views.NetworkNodeViewSet.as_view({"patch": "partial_update"}), name="node-update"),
    path("nodes/<int:pk>/delete/", views.NetworkNodeViewSet.as_view({"delete": "destroy"}), name="node-delete"),
    path("token/", TokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
]
