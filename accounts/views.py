from django.contrib.auth import get_user_model
from django.db.models import Count
from django.shortcuts import get_object_or_404
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema, OpenApiParameter
from rest_framework import generics, status
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.serializers import UserSerializer, UserDetailSerializer
from social.models import Follow


class CreateUserView(generics.CreateAPIView):
    serializer_class = UserSerializer
    permission_classes = (AllowAny,)


@extend_schema(
    parameters=[
        OpenApiParameter(
            "username",
            type=OpenApiTypes.STR,
            description="Filter by username (ex. ?username=alex)",
            required=False,
        ),
    ]
)
class UserListView(generics.ListAPIView):
    queryset = get_user_model().objects.all()
    serializer_class = UserDetailSerializer
    permission_classes = (AllowAny,)

    def get_queryset(self):
        username = self.request.query_params.get("username")
        queryset = self.queryset

        if username:
            queryset = queryset.filter(username__icontains=username)

        return queryset.distinct()


class UserDetailView(generics.RetrieveAPIView):
    serializer_class = UserDetailSerializer
    permission_classes = (AllowAny,)

    def get_queryset(self):
        return get_user_model().objects.annotate(
            followers_count=Count("incoming_follows", distinct=True),
            following_count=Count("outgoing_follows", distinct=True),
        )


class UserFollowersView(generics.ListAPIView):
    permission_classes = (IsAuthenticated,)
    serializer_class = UserDetailSerializer

    def get_queryset(self):
        pk = self.kwargs["pk"]

        queryset = (
            get_user_model()
            .objects.filter(outgoing_follows__following__id=pk)
            .distinct()
        )
        return queryset


class UserFollowingsView(generics.ListAPIView):
    permission_classes = (IsAuthenticated,)
    serializer_class = UserDetailSerializer

    def get_queryset(self):
        pk = self.kwargs["pk"]

        queryset = (
            get_user_model()
            .objects.filter(incoming_follows__follower__pk=pk)
            .distinct()
        )
        return queryset


class ManageUserView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = UserDetailSerializer
    permission_classes = (IsAuthenticated,)

    def get_queryset(self):
        return get_user_model().objects.annotate(
            followers_count=Count("incoming_follows", distinct=True),
            following_count=Count("outgoing_follows", distinct=True),
        )

    def get_object(self):
        return self.get_queryset().get(pk=self.request.user.pk)


class FollowUserView(APIView):
    permission_classes = (IsAuthenticated,)

    def post(self, request, pk):
        user_to_follow = get_object_or_404(get_user_model(), pk=pk)

        Follow.objects.get_or_create(follower=request.user, following=user_to_follow)
        return Response({"followed": True}, status=status.HTTP_200_OK)

    def delete(self, request, pk):
        user_to_unfollow = get_object_or_404(get_user_model(), pk=pk)
        Follow.objects.filter(
            follower=request.user, following=user_to_unfollow
        ).delete()

        return Response({"followed": False}, status=status.HTTP_200_OK)
