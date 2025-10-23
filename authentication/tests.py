from django.urls import reverse
from django.contrib.auth.models import User
from rest_framework.test import APITestCase
from rest_framework import status
from rest_framework.authtoken.models import Token


class AuthenticationTestCase(APITestCase):
    def setUp(self):
        self.register_url = reverse('auth-register')
        self.login_url = reverse('auth-login')

        self.user_data = {
            'username': 'testuser',
            'email': 'test@example.com',
            'password': 'testpass123'
        }
        self.login_data = {
            'username': 'testuser',
            'password': 'testpass123'
        }

    def test_register(self):
        cases = [
            {
                'name': 'register user success',
                'input': self.user_data,
                'expected': {
                    'status': status.HTTP_201_CREATED,
                },
            },
            {
                'name': 'register user fails - duplicated username',
                'input': self.user_data,
                'expected': {
                    'status': status.HTTP_400_BAD_REQUEST,
                },
            },
            {
                'name': 'register user fails - missing fields',
                'input': {'username': 'testuser'},
                'expected': {
                    'status': status.HTTP_400_BAD_REQUEST,
                },
            },
            {
                'name': 'register user fails - invalid email',
                'input': {
                    'username': 'testuser',
                    'email': 'invalid-email',
                    'password': 'testpass123',
                },
                'expected': {
                    'status': status.HTTP_400_BAD_REQUEST,
                },
            }
        ]
        for case in cases:
            with self.subTest(case['name']):
                response = self.client.post(self.register_url, case['input'], format='json')
                self.assertEqual(response.status_code, case['expected']['status'])

    def test_login(self):
        self.client.post(self.register_url, self.user_data, format='json')

        cases = [
            {
                'name': 'login user success',
                'input': self.login_data,
                'expected': {
                    'status': status.HTTP_200_OK,
                },
            },
            {
                'name': 'login user fails - invalid credentials',
                'input': {'username': 'nonexistent', 'password': 'wrongpassword'},
                'expected': {
                    'status': status.HTTP_400_BAD_REQUEST,
                },
            },
            {
                'name': 'login user fails - missing fields',
                'input': {'username': 'testuser'},
                'expected': {
                    'status': status.HTTP_400_BAD_REQUEST,
                },
            },
        ]
        for case in cases:
            with self.subTest(case['name']):
                response = self.client.post(self.login_url, case['input'], format='json')
                self.assertEqual(response.status_code, case['expected']['status'])


class TokenAuthenticationTestCase(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.token = Token.objects.create(user=self.user)

    def test_authentication(self):
        cases = [
            {
                'name': 'authenticated request success',
                'input': {
                    'token': self.token.key,
                },
                'expected': {
                    'status': status.HTTP_200_OK,
                },
            },
            {
                'name': 'unauthenticated request fails',
                'input': {
                    'token': None,
                },
                'expected': {
                    'status': status.HTTP_401_UNAUTHORIZED,
                },
            },
            {
                'name': 'invalid token fails',
                'input': {
                    'token': 'invalid-token',
                },
                'expected': {
                    'status': status.HTTP_401_UNAUTHORIZED,
                },
            },
        ]
        for case in cases:
            with self.subTest(case['name']):
                self.client.credentials(HTTP_AUTHORIZATION=f"Token {case['input']['token']}")
                url = reverse('prompt-list')
                response = self.client.get(url)
                self.assertEqual(response.status_code, case['expected']['status'])
