from django.urls import reverse
from django.core.management import call_command
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Album, AlbumTrack, Artist, Song


class CatalogApiTests(APITestCase):
    def setUp(self):
        self.artist = Artist.objects.create(name="The Beatles")
        self.other_artist = Artist.objects.create(name="Radiohead")
        self.song = Song.objects.create(title="Come Together")
        self.album = Album.objects.create(title="Abbey Road", artist=self.artist, release_year=1969)

    def test_create_and_filter_album(self):
        response = self.client.post(
            reverse("album-list"),
            {"title": "OK Computer", "artist_id": self.other_artist.id, "release_year": 1997},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        response = self.client.get(reverse("album-list"), {"search": "abbey", "artist_id": self.artist.id})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 1)
        self.assertEqual(len(response.data["results"]), 1)

    def test_filter_artists_and_songs(self):
        Artist.objects.create(name="Radiohead")
        Song.objects.create(title="Karma Police")

        artists = self.client.get(reverse("artist-list"), {"search": "beat"})
        songs = self.client.get(reverse("song-list"), {"search": "karma"})

        self.assertEqual(artists.data["count"], 1)
        self.assertEqual(artists.data["results"][0]["name"], "The Beatles")
        self.assertEqual(songs.data["count"], 1)
        self.assertEqual(songs.data["results"][0]["title"], "Karma Police")

    def test_main_list_endpoints_are_paginated(self):
        for url_name in ["artist-list", "song-list", "album-list"]:
            response = self.client.get(reverse(url_name))
            self.assertEqual(response.status_code, status.HTTP_200_OK)
            self.assertEqual(set(response.data), {"count", "next", "previous", "results"})

    def test_same_song_can_be_added_to_two_albums(self):
        first = self.client.post(
            reverse("album-add-track", args=[self.album.id]),
            {"song_id": self.song.id, "track_number": 1},
            format="json",
        )
        second_album = Album.objects.create(title="Compilation", artist=self.artist, release_year=2000)
        second = self.client.post(
            reverse("album-add-track", args=[second_album.id]),
            {"song_id": self.song.id, "track_number": 4},
            format="json",
        )
        self.assertEqual(first.status_code, status.HTTP_201_CREATED)
        self.assertEqual(second.status_code, status.HTTP_201_CREATED)

    def test_duplicate_track_number_returns_conflict(self):
        payload = {"song_id": self.song.id, "track_number": 1}
        self.client.post(reverse("album-add-track", args=[self.album.id]), payload, format="json")
        other_song = Song.objects.create(title="Something")
        response = self.client.post(
            reverse("album-add-track", args=[self.album.id]),
            {"song_id": other_song.id, "track_number": 1},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_409_CONFLICT)
        self.assertEqual(response.data["code"], "track_conflict")

    def test_invalid_album_and_protected_delete(self):
        response = self.client.post(
            reverse("album-list"),
            {"title": "Future", "artist_id": self.artist.id, "release_year": 3000},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("release_year", response.data["fields"])
        response = self.client.delete(reverse("artist-detail", args=[self.artist.id]))
        self.assertEqual(response.status_code, status.HTTP_409_CONFLICT)

    def test_album_detail_orders_tracks(self):
        for number, title in [(2, "B"), (1, "A")]:
            song = Song.objects.create(title=title)
            self.client.post(
                reverse("album-add-track", args=[self.album.id]),
                {"song_id": song.id, "track_number": number},
                format="json",
            )
        response = self.client.get(reverse("album-detail", args=[self.album.id]))
        self.assertEqual([track["track_number"] for track in response.data["tracks"]], [1, 2])

    def test_reorder_tracks_updates_numbers_atomically(self):
        tracks = []
        for number, title in [(1, "A"), (2, "B"), (3, "C")]:
            song = Song.objects.create(title=title)
            tracks.append(
                self.client.post(
                    reverse("album-add-track", args=[self.album.id]),
                    {"song_id": song.id, "track_number": number},
                    format="json",
                ).data["id"]
            )

        response = self.client.post(
            reverse("album-reorder-tracks", args=[self.album.id]),
            {"track_ids": [tracks[2], tracks[0], tracks[1]]},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(
            [(track["id"], track["track_number"]) for track in response.data],
            [(tracks[2], 1), (tracks[0], 2), (tracks[1], 3)],
        )

    def test_seed_demo_is_idempotent(self):
        call_command("seed_demo")
        counts = [Artist.objects.count(), Album.objects.count(), Song.objects.count(), AlbumTrack.objects.count()]
        call_command("seed_demo")
        self.assertEqual(counts, [Artist.objects.count(), Album.objects.count(), Song.objects.count(), AlbumTrack.objects.count()])
