from django.db import IntegrityError, transaction
from rest_framework import serializers

from .models import Album, AlbumTrack, Artist, Song


class ArtistSerializer(serializers.ModelSerializer):
    class Meta:
        model = Artist
        fields = ["id", "name", "created_at", "updated_at"]
        read_only_fields = ["id", "created_at", "updated_at"]


class AlbumTrackSerializer(serializers.ModelSerializer):
    song_title = serializers.CharField(source="song.title", read_only=True)

    class Meta:
        model = AlbumTrack
        fields = ["id", "song", "song_title", "track_number"]
        read_only_fields = ["id", "song_title"]


class AlbumTrackWriteSerializer(serializers.Serializer):
    song = serializers.PrimaryKeyRelatedField(queryset=Song.objects.all())
    track_number = serializers.IntegerField(min_value=1)


class AlbumTrackPatchSerializer(serializers.Serializer):
    song = serializers.PrimaryKeyRelatedField(queryset=Song.objects.all(), required=False)
    track_number = serializers.IntegerField(min_value=1, required=False)

    def validate(self, attrs):
        if not attrs:
            raise serializers.ValidationError("Provide song and/or track_number.")
        return attrs


class AlbumListSerializer(serializers.ModelSerializer):
    artist_name = serializers.CharField(source="artist.name", read_only=True)
    track_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Album
        fields = [
            "id",
            "title",
            "artist",
            "artist_name",
            "year",
            "track_count",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "artist_name", "track_count", "created_at", "updated_at"]


class AlbumDetailSerializer(serializers.ModelSerializer):
    artist_name = serializers.CharField(source="artist.name", read_only=True)
    tracks = AlbumTrackSerializer(many=True, read_only=True)

    class Meta:
        model = Album
        fields = [
            "id",
            "title",
            "artist",
            "artist_name",
            "year",
            "tracks",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "artist_name", "tracks", "created_at", "updated_at"]

    def create(self, validated_data):
        tracks_raw = self.initial_data.get("tracks", [])
        if tracks_raw is None:
            tracks_raw = []
        track_serializer = AlbumTrackWriteSerializer(data=tracks_raw, many=True)
        track_serializer.is_valid(raise_exception=True)
        try:
            with transaction.atomic():
                album = Album.objects.create(**validated_data)
                for track in track_serializer.validated_data:
                    AlbumTrack.objects.create(album=album, **track)
        except IntegrityError as exc:
            raise serializers.ValidationError(
                {"tracks": ["Duplicate track number or song on this album."]}
            ) from exc
        return album


class SongSerializer(serializers.ModelSerializer):
    album_count = serializers.SerializerMethodField()

    class Meta:
        model = Song
        fields = ["id", "title", "album_count", "created_at", "updated_at"]
        read_only_fields = ["id", "album_count", "created_at", "updated_at"]

    def get_album_count(self, obj) -> int:
        if hasattr(obj, "album_count"):
            return obj.album_count
        return obj.album_tracks.count()
