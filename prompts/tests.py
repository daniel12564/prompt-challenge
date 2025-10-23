import numpy as np
from django.urls import reverse
from django.contrib.auth.models import User
from rest_framework.test import APITestCase
from rest_framework import status
from rest_framework.authtoken.models import Token
from unittest.mock import patch, MagicMock

from prompts.models import Prompt


class PromptsTestCase(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.token = Token.objects.create(user=self.user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Token {self.token.key}')

        self.prompts_url = reverse('prompt-list')

        self.prompt_data = {'prompt': 'What is AI?'}

    def test_create_prompt_success(self):
        with patch('prompts.services.llm_service.LLMService.generate_response') as mock_llm, \
             patch('prompts.services.vector_service.VectorSimilarityService.generate_embedding') as mock_embedding, \
             patch('prompts.services.vector_service.VectorSimilarityService.add_prompt_to_collection') as mock_add_prompt:

            mock_llm.return_value = "AI is a field of computer science..."
            mock_embedding.return_value = np.array([0.1, 0.2, 0.3, 0.4, 0.5])
            mock_add_prompt.return_value = None

            response = self.client.post(self.prompts_url, self.prompt_data, format='json')
            self.assertEqual(response.status_code, status.HTTP_201_CREATED)
            self.assertIn('id', response.data)
            self.assertIn('prompt', response.data)
            self.assertIn('response', response.data)
            self.assertEqual(response.data['prompt'], self.prompt_data['prompt'])
            self.assertTrue(Prompt.objects.filter(user=self.user).exists())

    def test_create_prompt_missing_data(self):
        response = self.client.post(self.prompts_url, {}, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_create_prompt_unauthenticated(self):
        self.client.credentials()
        response = self.client.post(self.prompts_url, self.prompt_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)


class SimilarPromptsTestCase(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.token = Token.objects.create(user=self.user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Token {self.token.key}')
        
        self.similar_url = reverse('prompt-similar')

    def test_similar_prompts_success(self):
        with patch('prompts.services.vector_service.VectorSimilarityService.find_similar_prompts') as mock_find:
            mock_find.return_value = [
                {
                    'prompt': 'What is machine learning?',
                    'similarity': 0.85
                },
                {
                    'prompt': 'How does AI work?',
                    'similarity': 0.78
                }
            ]

            query = 'artificial intelligence'
            response = self.client.get(self.similar_url, {'query': query})

            self.assertEqual(response.status_code, status.HTTP_200_OK)
            self.assertIn('query', response.data)
            self.assertIn('similar_prompts', response.data)
            self.assertIn('count', response.data)
            self.assertEqual(response.data['query'], query)
            self.assertEqual(len(response.data['similar_prompts']), 2)

    def test_similar_prompts_missing_query(self):
        response = self.client.get(self.similar_url)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('error', response.data)

    def test_similar_prompts_empty_query(self):
        response = self.client.get(self.similar_url, {'query': ''})
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('error', response.data)

    def test_similar_prompts_unauthenticated(self):
        self.client.credentials()

        response = self.client.get(self.similar_url, {'query': 'test'})
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_similar_prompts_no_results(self):
        with patch('prompts.services.vector_service.VectorSimilarityService.find_similar_prompts') as mock_find:
            mock_find.return_value = []

            response = self.client.get(self.similar_url, {'query': 'nonexistent topic'})

            self.assertEqual(response.status_code, status.HTTP_200_OK)
            self.assertEqual(len(response.data['similar_prompts']), 0)
            self.assertEqual(response.data['count'], 0)

    def test_similar_prompts_service_error(self):
        with patch('prompts.services.vector_service.VectorSimilarityService.find_similar_prompts') as mock_find:
            mock_find.side_effect = Exception("Service error")

            response = self.client.get(self.similar_url, {'query': 'test'})

            self.assertEqual(response.status_code, status.HTTP_500_INTERNAL_SERVER_ERROR)
            self.assertIn('error', response.data)


class WebSocketTestCase(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.token = Token.objects.create(user=self.user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Token {self.token.key}')

        self.prompts_url = reverse('prompt-list')

    def test_create_prompt_with_websocket(self):
        prompt_data = {
            'prompt': 'What is AI?',
            'use_websocket': True
        }

        with patch('prompts.services.llm_service.LLMService.generate_response') as mock_llm, \
             patch('prompts.services.vector_service.VectorSimilarityService.generate_embedding') as mock_embedding, \
             patch('prompts.services.vector_service.VectorSimilarityService.add_prompt_to_collection') as mock_add_prompt, \
             patch('channels.layers.get_channel_layer') as mock_channel_layer, \
             patch('asgiref.sync.async_to_sync') as mock_async:

            mock_llm.return_value = "Test response"
            mock_embedding.return_value = np.array([0.1, 0.2, 0.3, 0.4, 0.5])
            mock_add_prompt.return_value = None

            mock_channel = MagicMock()
            mock_channel_layer.return_value = mock_channel
            mock_async_func = MagicMock()
            mock_async.return_value = mock_async_func

            response = self.client.post(self.prompts_url, prompt_data, format='json')

            self.assertEqual(response.status_code, status.HTTP_201_CREATED)
            self.assertIn('message', response.data)
            self.assertEqual(response.data['message'], 'Prompt processing started via WebSocket')

            mock_async.assert_called_once()
            mock_async_func.assert_called_once()

    def test_create_prompt_without_websocket(self):
        with patch('prompts.services.llm_service.LLMService.generate_response') as mock_llm, \
             patch('prompts.services.vector_service.VectorSimilarityService.generate_embedding') as mock_embedding, \
             patch('prompts.services.vector_service.VectorSimilarityService.add_prompt_to_collection') as mock_add_prompt:

            mock_llm.return_value = "Test response"
            mock_embedding.return_value = np.array([0.1, 0.2, 0.3, 0.4, 0.5])
            mock_add_prompt.return_value = None

            prompt_data = {
                'prompt': 'What is AI?',
                'use_websocket': False
            }

            response = self.client.post(self.prompts_url, prompt_data, format='json')

            self.assertEqual(response.status_code, status.HTTP_201_CREATED)
            self.assertIn('id', response.data)
            self.assertIn('prompt', response.data)
            self.assertIn('response', response.data)
