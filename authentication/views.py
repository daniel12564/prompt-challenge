import logging
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.authtoken.models import Token
from django.contrib.auth import login

from authentication.serializers import UserRegistrationSerializer, UserLoginSerializer

logger = logging.getLogger(__name__)


class UserViewSet(viewsets.GenericViewSet):
    permission_classes = [AllowAny]

    def get_serializer_class(self):
        if self.action == 'register':
            return UserRegistrationSerializer
        elif self.action == 'login':
            return UserLoginSerializer

    @action(detail=False, methods=['post'])
    def register(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            user = serializer.save()
            token, __ = Token.objects.get_or_create(user=user)
            return Response(
                {
                    'token': token.key,
                    'username': user.username
                },
                status=status.HTTP_201_CREATED
            )
        except Exception as e:
            logger.error(f'Failed to register user: {e}')
            return Response(
                {'error': 'Failed to register user.'},
                status=status.HTTP_400_BAD_REQUEST
            )

    @action(detail=False, methods=['post'])
    def login(self, request):
        try:
            serializer = self.get_serializer(data=request.data)
            serializer.is_valid(raise_exception=True)
            user = serializer.validated_data['user']
            token, __ = Token.objects.get_or_create(user=user)

            login(request, user)

            return Response(
                {
                    'token': token.key,
                    'username': user.username
                },
                status=status.HTTP_200_OK
            )
        except Exception as e:
            logger.error(f'Failed to login user: {e}')
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )
