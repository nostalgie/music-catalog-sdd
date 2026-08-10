from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class TimeStampedModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class Artist(TimeStampedModel):
    name = models.CharField(max_length=255, unique=True)

    class Meta:
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name


class Album(TimeStampedModel):
    title = models.CharField(max_length=255)
    artist = models.ForeignKey(Artist, on_delete=models.CASCADE, related_name="albums")
    year = models.PositiveIntegerField(
        validators=[MinValueValidator(1900), MaxValueValidator(2100)]
    )

    class Meta:
        ordering = ["-year", "title"]
        indexes = [
            models.Index(fields=["artist", "year"]),
        ]

    def __str__(self) -> str:
        return f"{self.title} ({self.year})"


class Song(TimeStampedModel):
    title = models.CharField(max_length=255, unique=True)

    class Meta:
        ordering = ["title"]

    def __str__(self) -> str:
        return self.title


class AlbumTrack(TimeStampedModel):
    album = models.ForeignKey(Album, on_delete=models.CASCADE, related_name="tracks")
    song = models.ForeignKey(Song, on_delete=models.CASCADE, related_name="album_tracks")
    track_number = models.PositiveIntegerField(validators=[MinValueValidator(1)])

    class Meta:
        ordering = ["track_number"]
        constraints = [
            models.UniqueConstraint(
                fields=["album", "track_number"],
                name="unique_album_track_number",
            ),
            models.UniqueConstraint(
                fields=["album", "song"],
                name="unique_album_song",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.album_id}#{self.track_number}: {self.song}"
