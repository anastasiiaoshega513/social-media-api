from django.contrib.auth import get_user_model
from django.shortcuts import get_object_or_404
from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.serializers import UserSerializer, UserDetailSerializer
from social.models import Follow


class CreateUserView(generics.CreateAPIView):
    serializer_class = UserSerializer
    permission_classes = (AllowAny,)


class UserDetailView(generics.RetrieveAPIView):
    queryset = get_user_model().objects.all()
    serializer_class = UserDetailSerializer
    permission_classes = (IsAuthenticated,)


class ManageUserView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = UserSerializer
    permission_classes = (IsAuthenticated,)

    def get_object(self):
        return self.request.user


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
