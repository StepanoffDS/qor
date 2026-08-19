from django.db import models


class TimestampedModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class Artist(TimestampedModel):
    name = models.CharField(max_length=200)

    def __str__(self):
        return self.name


class Song(TimestampedModel):
    title = models.CharField(max_length=200)

    def __str__(self):
        return self.title


class Album(TimestampedModel):
    title = models.CharField(max_length=200)
    artist = models.ForeignKey(Artist, on_delete=models.PROTECT, related_name="albums")
    release_year = models.PositiveIntegerField()

    def __str__(self):
        return self.title


class AlbumTrack(models.Model):
    album = models.ForeignKey(Album, on_delete=models.CASCADE, related_name="tracks")
    song = models.ForeignKey(Song, on_delete=models.PROTECT, related_name="album_tracks")
    track_number = models.PositiveIntegerField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["album", "track_number"], name="unique_album_track_number"
            ),
            models.UniqueConstraint(
                fields=["album", "song"], name="unique_album_song"
            ),
        ]

    def __str__(self):
        return f"{self.album}: {self.track_number}. {self.song}"
