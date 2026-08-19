from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView
from rest_framework.routers import DefaultRouter

from catalog.views import AlbumViewSet, ArtistViewSet, SongViewSet

router = DefaultRouter()
router.register("artists", ArtistViewSet)
router.register("songs", SongViewSet)
router.register("albums", AlbumViewSet)

urlpatterns = [
    path("api/v1/", include(router.urls)),
    path("api/v1/", include("catalog.urls")),
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger-ui"),
]
