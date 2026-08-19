from django.urls import path

from .views import AlbumTrackDetailView

urlpatterns = [
    path("albums/<int:album_id>/tracks/<int:track_id>/", AlbumTrackDetailView.as_view()),
]
