from datetime import date

from rest_framework import serializers

from .models import Album, AlbumTrack, Artist, Song


class StrictModelSerializer(serializers.ModelSerializer):
    def to_internal_value(self, data):
        allowed = set(self.fields)
        unknown = sorted(set(data) - allowed)
        if unknown:
            raise serializers.ValidationError(
                {field: ["This field is not allowed."] for field in unknown}
            )
        return super().to_internal_value(data)


class TrimmedNameMixin:
    def validate_name(self, value):
        value = value.strip()
        if not value:
            raise serializers.ValidationError("This field may not be blank.")
        return value


class TrimmedTitleMixin:
    def validate_title(self, value):
        value = value.strip()
        if not value:
            raise serializers.ValidationError("This field may not be blank.")
        return value


class ArtistSerializer(TrimmedNameMixin, StrictModelSerializer):
    class Meta:
        model = Artist
        fields = ["id", "name", "created_at", "updated_at"]
        read_only_fields = ["id", "created_at", "updated_at"]


class SongSerializer(TrimmedTitleMixin, StrictModelSerializer):
    class Meta:
        model = Song
        fields = ["id", "title", "created_at", "updated_at"]
        read_only_fields = ["id", "created_at", "updated_at"]


class AlbumTrackSerializer(StrictModelSerializer):
    track_number = serializers.IntegerField(min_value=1)
    song = SongSerializer(read_only=True)
    song_id = serializers.PrimaryKeyRelatedField(
        source="song", queryset=Song.objects.all(), write_only=True
    )

    class Meta:
        model = AlbumTrack
        fields = ["id", "track_number", "song", "song_id", "created_at"]
        read_only_fields = ["id", "song", "created_at"]


class AlbumTrackReorderSerializer(serializers.Serializer):
    track_ids = serializers.ListField(
        child=serializers.IntegerField(min_value=1), allow_empty=False
    )

    def to_internal_value(self, data):
        unknown = sorted(set(data) - {"track_ids"})
        if unknown:
            raise serializers.ValidationError(
                {field: ["This field is not allowed."] for field in unknown}
            )
        return super().to_internal_value(data)


class AlbumSerializer(TrimmedTitleMixin, StrictModelSerializer):
    release_year = serializers.IntegerField(min_value=1000, max_value=date.today().year)
    artist = ArtistSerializer(read_only=True)
    artist_id = serializers.PrimaryKeyRelatedField(
        source="artist", queryset=Artist.objects.all(), write_only=True
    )
    tracks = AlbumTrackSerializer(many=True, read_only=True)

    class Meta:
        model = Album
        fields = [
            "id",
            "title",
            "artist",
            "artist_id",
            "release_year",
            "tracks",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "artist", "tracks", "created_at", "updated_at"]
