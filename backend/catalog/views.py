from django.db import IntegrityError, transaction
from django.db.models import Count, Prefetch
from drf_spectacular.utils import OpenApiParameter, extend_schema, extend_schema_view
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Album, AlbumTrack, Artist, Song
from .serializers import (
    AlbumDetailSerializer,
    AlbumListSerializer,
    AlbumTrackPatchSerializer,
    AlbumTrackSerializer,
    AlbumTrackWriteSerializer,
    ArtistSerializer,
    SongSerializer,
)


@extend_schema_view(
    list=extend_schema(
        parameters=[
            OpenApiParameter(
                name="q", description="Search by artist name", required=False, type=str
            ),
        ]
    )
)
class ArtistViewSet(viewsets.ModelViewSet):
    serializer_class = ArtistSerializer
    queryset = Artist.objects.all().order_by("name")

    def get_queryset(self):
        qs = super().get_queryset()
        q = self.request.query_params.get("q")
        if q:
            qs = qs.filter(name__icontains=q)
        return qs.order_by("name")


@extend_schema_view(
    list=extend_schema(
        parameters=[
            OpenApiParameter(
                name="q", description="Search by album title", required=False, type=str
            ),
            OpenApiParameter(
                name="artist", description="Filter by artist id", required=False, type=int
            ),
            OpenApiParameter(
                name="year", description="Filter by exact year", required=False, type=int
            ),
        ]
    )
)
class AlbumViewSet(viewsets.ModelViewSet):
    def get_queryset(self):
        if self.action == "retrieve":
            qs = Album.objects.select_related("artist").prefetch_related(
                Prefetch(
                    "tracks",
                    queryset=AlbumTrack.objects.select_related("song").order_by(
                        "track_number"
                    ),
                )
            )
        else:
            qs = Album.objects.select_related("artist").annotate(
                track_count=Count("tracks")
            ).order_by("-year", "title")

        q = self.request.query_params.get("q")
        if q:
            qs = qs.filter(title__icontains=q)
        artist = self.request.query_params.get("artist")
        if artist:
            qs = qs.filter(artist_id=artist)
        year = self.request.query_params.get("year")
        if year:
            qs = qs.filter(year=year)
        return qs

    def get_serializer_class(self):
        if self.action == "list":
            return AlbumListSerializer
        return AlbumDetailSerializer

    @extend_schema(request=AlbumTrackWriteSerializer, responses={201: AlbumTrackSerializer})
    @action(detail=True, methods=["post"], url_path="tracks")
    def add_track(self, request, pk=None):
        album = self.get_object()
        serializer = AlbumTrackWriteSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            with transaction.atomic():
                track = AlbumTrack.objects.create(
                    album=album, **serializer.validated_data
                )
        except IntegrityError:
            return Response(
                {"detail": "Duplicate track number or song already on this album."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        return Response(AlbumTrackSerializer(track).data, status=status.HTTP_201_CREATED)

    @extend_schema(
        request=AlbumTrackPatchSerializer, responses={200: AlbumTrackSerializer}
    )
    @action(
        detail=True,
        methods=["patch", "delete"],
        url_path=r"tracks/(?P<track_id>[^/.]+)",
    )
    def manage_track(self, request, pk=None, track_id=None):
        album = self.get_object()
        try:
            track = album.tracks.select_related("song").get(pk=track_id)
        except AlbumTrack.DoesNotExist:
            return Response({"detail": "Not found."}, status=status.HTTP_404_NOT_FOUND)

        if request.method == "DELETE":
            track.delete()
            return Response(status=status.HTTP_204_NO_CONTENT)

        serializer = AlbumTrackPatchSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        if "song" in data:
            track.song = data["song"]
        if "track_number" in data:
            track.track_number = data["track_number"]
        try:
            with transaction.atomic():
                track.save()
        except IntegrityError:
            return Response(
                {"detail": "Duplicate track number or song already on this album."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        return Response(AlbumTrackSerializer(track).data)


@extend_schema_view(
    list=extend_schema(
        parameters=[
            OpenApiParameter(
                name="q", description="Search by song title", required=False, type=str
            ),
        ]
    )
)
class SongViewSet(viewsets.ModelViewSet):
    serializer_class = SongSerializer

    def get_queryset(self):
        qs = Song.objects.annotate(
            album_count=Count("album_tracks", distinct=True)
        ).order_by("title")
        q = self.request.query_params.get("q")
        if q:
            qs = qs.filter(title__icontains=q)
        return qs
