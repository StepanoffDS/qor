from django.db import IntegrityError, transaction
from django.db.models import Prefetch
from django.db.models.deletion import ProtectedError
from django.shortcuts import get_object_or_404
from rest_framework import serializers, status, viewsets
from rest_framework.decorators import action
from rest_framework.generics import GenericAPIView
from rest_framework.response import Response
from drf_spectacular.utils import extend_schema

from .exceptions import ConflictError
from .models import Album, AlbumTrack, Artist, Song
from .serializers import (
    AlbumSerializer,
    AlbumTrackReorderSerializer,
    AlbumTrackSerializer,
    ArtistSerializer,
    SongSerializer,
)


class ProtectedDeleteMixin:
    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        try:
            instance.delete()
        except ProtectedError:
            raise ConflictError("This resource is still used by other records.", "related_resource")
        return Response(status=status.HTTP_204_NO_CONTENT)


class ArtistViewSet(ProtectedDeleteMixin, viewsets.ModelViewSet):
    queryset = Artist.objects.all().order_by("name")
    serializer_class = ArtistSerializer

    def get_queryset(self):
        queryset = super().get_queryset()
        search = self.request.query_params.get("search")
        return queryset.filter(name__icontains=search.strip()) if search else queryset


class SongViewSet(ProtectedDeleteMixin, viewsets.ModelViewSet):
    queryset = Song.objects.all().order_by("title")
    serializer_class = SongSerializer

    def get_queryset(self):
        queryset = super().get_queryset()
        search = self.request.query_params.get("search")
        return queryset.filter(title__icontains=search.strip()) if search else queryset


class AlbumViewSet(viewsets.ModelViewSet):
    serializer_class = AlbumSerializer
    queryset = Album.objects.select_related("artist").prefetch_related(
        Prefetch("tracks", queryset=AlbumTrack.objects.select_related("song").order_by("track_number"))
    ).order_by("title")

    def get_queryset(self):
        queryset = super().get_queryset()
        search = self.request.query_params.get("search")
        artist_id = self.request.query_params.get("artist_id")
        release_year = self.request.query_params.get("release_year")
        if search:
            queryset = queryset.filter(title__icontains=search.strip())
        if artist_id:
            queryset = queryset.filter(artist_id=artist_id)
        if release_year:
            queryset = queryset.filter(release_year=release_year)
        return queryset

    @extend_schema(request=AlbumTrackSerializer, responses={201: AlbumTrackSerializer})
    @action(detail=True, methods=["post"], url_path="tracks")
    def add_track(self, request, pk=None):
        album = self.get_object()
        serializer = AlbumTrackSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self._ensure_track_is_available(album, serializer.validated_data)
        try:
            with transaction.atomic():
                track = AlbumTrack.objects.create(album=album, **serializer.validated_data)
        except IntegrityError:
            raise ConflictError("Track number or song is already used in this album.", "track_conflict")
        return Response(AlbumTrackSerializer(track).data, status=status.HTTP_201_CREATED)

    @extend_schema(request=AlbumTrackReorderSerializer, responses=AlbumTrackSerializer(many=True))
    @action(detail=True, methods=["post"], url_path="tracks/reorder", pagination_class=None)
    def reorder_tracks(self, request, pk=None):
        album = self.get_object()
        serializer = AlbumTrackReorderSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        track_ids = serializer.validated_data["track_ids"]

        with transaction.atomic():
            tracks = list(AlbumTrack.objects.select_for_update().filter(album=album))
            if len(track_ids) != len(tracks) or {track.id for track in tracks} != set(track_ids):
                raise serializers.ValidationError(
                    {"track_ids": ["Provide every album track exactly once."]}
                )

            offset = (max(track.track_number for track in tracks) if tracks else 0) + len(tracks) + 1
            for track in tracks:
                track.track_number += offset
            AlbumTrack.objects.bulk_update(tracks, ["track_number"])

            tracks_by_id = {track.id: track for track in tracks}
            for number, track_id in enumerate(track_ids, start=1):
                tracks_by_id[track_id].track_number = number
            AlbumTrack.objects.bulk_update(tracks, ["track_number"])

        ordered_tracks = AlbumTrack.objects.filter(album=album).select_related("song").order_by("track_number")
        return Response(AlbumTrackSerializer(ordered_tracks, many=True).data)

    @staticmethod
    def _ensure_track_is_available(album, data, instance=None):
        track_number = data.get("track_number", getattr(instance, "track_number", None))
        song = data.get("song", getattr(instance, "song", None))
        by_number = AlbumTrack.objects.filter(album=album, track_number=track_number)
        by_song = AlbumTrack.objects.filter(album=album, song=song)
        if instance:
            by_number = by_number.exclude(pk=instance.pk)
            by_song = by_song.exclude(pk=instance.pk)
        if by_number.exists() or by_song.exists():
            raise ConflictError("Track number or song is already used in this album.", "track_conflict")


class AlbumTrackDetailView(GenericAPIView):
    serializer_class = AlbumTrackSerializer

    def get_object(self, album_id, track_id):
        return get_object_or_404(AlbumTrack, pk=track_id, album_id=album_id)

    def patch(self, request, album_id, track_id):
        track = self.get_object(album_id, track_id)
        serializer = AlbumTrackSerializer(track, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        AlbumViewSet._ensure_track_is_available(track.album, serializer.validated_data, track)
        try:
            with transaction.atomic():
                serializer.save()
        except IntegrityError:
            raise ConflictError("Track number or song is already used in this album.", "track_conflict")
        return Response(AlbumTrackSerializer(track).data)

    def delete(self, request, album_id, track_id):
        track = self.get_object(album_id, track_id)
        track.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
