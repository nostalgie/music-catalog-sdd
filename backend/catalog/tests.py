from django.db import IntegrityError
from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Album, AlbumTrack, Artist, Song


class ModelConstraintTests(TestCase):
    def setUp(self):
        self.artist = Artist.objects.create(name="Radiohead")
        self.album = Album.objects.create(title="OK Computer", artist=self.artist, year=1997)
        self.song = Song.objects.create(title="Airbag")

    def test_unique_track_number_per_album(self):
        AlbumTrack.objects.create(album=self.album, song=self.song, track_number=1)
        other = Song.objects.create(title="Paranoid Android")
        with self.assertRaises(IntegrityError):
            AlbumTrack.objects.create(album=self.album, song=other, track_number=1)

    def test_same_song_on_different_albums(self):
        AlbumTrack.objects.create(album=self.album, song=self.song, track_number=1)
        other_album = Album.objects.create(title="Best Of", artist=self.artist, year=2008)
        AlbumTrack.objects.create(album=other_album, song=self.song, track_number=3)
        self.assertEqual(self.song.album_tracks.count(), 2)

    def test_unique_song_per_album(self):
        AlbumTrack.objects.create(album=self.album, song=self.song, track_number=1)
        with self.assertRaises(IntegrityError):
            AlbumTrack.objects.create(album=self.album, song=self.song, track_number=2)


class ArtistAPITests(APITestCase):
    def test_crud_and_search(self):
        url = reverse("artist-list")
        resp = self.client.post(url, {"name": "Radiohead"}, format="json")
        self.assertEqual(resp.status_code, status.HTTP_201_CREATED)
        artist_id = resp.data["id"]

        resp = self.client.get(url, {"q": "radio"})
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertEqual(resp.data["count"], 1)

        detail = reverse("artist-detail", args=[artist_id])
        resp = self.client.patch(detail, {"name": "Radiohead (UK)"}, format="json")
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertEqual(resp.data["name"], "Radiohead (UK)")

        resp = self.client.delete(detail)
        self.assertEqual(resp.status_code, status.HTTP_204_NO_CONTENT)


class AlbumSongTrackAPITests(APITestCase):
    def setUp(self):
        self.artist = Artist.objects.create(name="Radiohead")
        self.song = Song.objects.create(title="Airbag")
        self.song2 = Song.objects.create(title="Karma Police")

    def test_album_filters_and_tracks(self):
        album_resp = self.client.post(
            reverse("album-list"),
            {
                "title": "OK Computer",
                "artist": self.artist.id,
                "year": 1997,
                "tracks": [{"song": self.song.id, "track_number": 1}],
            },
            format="json",
        )
        self.assertEqual(album_resp.status_code, status.HTTP_201_CREATED)
        album_id = album_resp.data["id"]
        self.assertEqual(len(album_resp.data["tracks"]), 1)

        list_resp = self.client.get(
            reverse("album-list"),
            {"artist": self.artist.id, "year": 1997, "q": "OK"},
        )
        self.assertEqual(list_resp.status_code, status.HTTP_200_OK)
        self.assertEqual(list_resp.data["count"], 1)
        self.assertEqual(list_resp.data["results"][0]["track_count"], 1)

        track_resp = self.client.post(
            reverse("album-add-track", args=[album_id]),
            {"song": self.song2.id, "track_number": 2},
            format="json",
        )
        self.assertEqual(track_resp.status_code, status.HTTP_201_CREATED)

        dup = self.client.post(
            reverse("album-add-track", args=[album_id]),
            {"song": self.song.id, "track_number": 3},
            format="json",
        )
        self.assertEqual(dup.status_code, status.HTTP_400_BAD_REQUEST)

        songs = self.client.get(reverse("song-list"), {"q": "Air"})
        self.assertEqual(songs.status_code, status.HTTP_200_OK)
        self.assertEqual(songs.data["count"], 1)
        self.assertEqual(songs.data["results"][0]["album_count"], 1)


class SeedArtistsCommandTests(APITestCase):
    def test_seed_is_idempotent_and_searchable(self):
        from django.core.management import call_command

        call_command("seed_artists")
        first_count = Artist.objects.count()
        self.assertGreaterEqual(first_count, 200)

        call_command("seed_artists")
        self.assertEqual(Artist.objects.count(), first_count)

        resp = self.client.get(reverse("artist-list"), {"q": "radio", "page_size": 20})
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(resp.data["count"], 1)
        names = [row["name"].lower() for row in resp.data["results"]]
        self.assertTrue(any("radio" in n for n in names))
