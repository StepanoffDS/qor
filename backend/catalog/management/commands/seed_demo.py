from django.core.management.base import BaseCommand
from django.db import transaction

from catalog.models import Album, AlbumTrack, Artist, Song


ARTISTS = [
    "The Beatles",
    "Radiohead",
    "Daft Punk",
    "Pink Floyd",
    "Nirvana",
    "The Rolling Stones",
    "Bob Dylan",
]

ALBUMS = [
    ("Abbey Road", "The Beatles", 1969),
    ("The Beatles Collection", "The Beatles", 1982),
    ("OK Computer", "Radiohead", 1997),
    ("Discovery", "Daft Punk", 2001),
    ("The Dark Side of the Moon", "Pink Floyd", 1973),
    ("Nevermind", "Nirvana", 1991),
    ("Highway 61 Revisited", "Bob Dylan", 1965),
]

SONGS = [
    "Come Together",
    "Something",
    "Karma Police",
    "Paranoid Android",
    "One More Time",
    "Digital Love",
    "Breathe",
    "Smells Like Teen Spirit",
]

TRACKS = [
    ("Abbey Road", "The Beatles", "Come Together", 1),
    ("Abbey Road", "The Beatles", "Something", 2),
    ("The Beatles Collection", "The Beatles", "Something", 7),
    ("OK Computer", "Radiohead", "Paranoid Android", 1),
    ("OK Computer", "Radiohead", "Karma Police", 6),
    ("Discovery", "Daft Punk", "One More Time", 1),
    ("Discovery", "Daft Punk", "Digital Love", 3),
    ("The Dark Side of the Moon", "Pink Floyd", "Breathe", 1),
    ("Nevermind", "Nirvana", "Smells Like Teen Spirit", 1),
]


class Command(BaseCommand):
    help = "Create idempotent demo data for local development."

    @transaction.atomic
    def handle(self, *args, **options):
        artists = {name: Artist.objects.get_or_create(name=name)[0] for name in ARTISTS}
        songs = {title: Song.objects.get_or_create(title=title)[0] for title in SONGS}
        albums = {
            title: Album.objects.get_or_create(
                title=title,
                artist=artists[artist_name],
                release_year=release_year,
            )[0]
            for title, artist_name, release_year in ALBUMS
        }

        for album_title, artist_name, song_title, track_number in TRACKS:
            AlbumTrack.objects.get_or_create(
                album=albums[album_title],
                song=songs[song_title],
                defaults={"track_number": track_number},
            )

        self.stdout.write(self.style.SUCCESS("Demo data is ready."))
