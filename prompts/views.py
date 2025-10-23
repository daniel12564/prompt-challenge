import logging
from django.db import transaction
from rest_framework import viewsets, mixins, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from prompts.models import Prompt
from prompts.serializers import PromptCreateSerializer, PromptSerializer
from prompts.services import llm_service, vector_service
from .throttling import PromptUserSecondThrottle, PromptUserMinuteThrottle

logger = logging.getLogger(__name__)


class PromptViewSet(viewsets.GenericViewSet, mixins.CreateModelMixin, mixins.ListModelMixin):
    permission_classes = [IsAuthenticated]

    def get_serializer_class(self):
        if self.action == 'create':
            return PromptCreateSerializer
        return PromptSerializer

    def get_queryset(self):
        return Prompt.objects.filter(user=self.request.user)

    def get_throttles(self):
        if self.action == 'create':
            return [PromptUserSecondThrottle(), PromptUserMinuteThrottle()]
        return super().get_throttles()

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        use_websocket = request.data.get('use_websocket', False)

        try:
            with transaction.atomic():
                prompt_instance = serializer.save()

                response_text = llm_service.generate_response(prompt_instance.prompt)
                prompt_instance.response = response_text

                embedding = vector_service.generate_embedding(prompt_instance.prompt)
                prompt_instance.set_embedding(embedding)
                prompt_instance.save()
                vector_service.add_prompt_to_collection(prompt_instance)

                if use_websocket:
                    from channels.layers import get_channel_layer
                    from asgiref.sync import async_to_sync
                    
                    channel_layer = get_channel_layer()
                    room_group_name = f'user_{request.user.id}'

                    async_to_sync(channel_layer.group_send)(
                        room_group_name,
                        {
                            'type': 'prompt',
                            'prompt': response_text
                        }
                    )
                    response_data = {
                        'message': 'Prompt processing started via WebSocket',
                    }
                else:
                    response_data = PromptSerializer(prompt_instance).data

                return Response(response_data, status=status.HTTP_201_CREATED)
        except Exception as e:
            logger.error(f'Error creating prompt: {str(e)}')
            return Response(
                {'error': 'Failed to process prompt. Please try again.'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    @action(detail=False, methods=['get'])
    def similar(self, request):
        query = request.query_params.get('query', '')
        if not query:
            return Response(
                {'error': 'Query parameter is required'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            similar_prompts = vector_service.find_similar_prompts(query, top_k=5)
            return Response(
                {
                    'query': query,
                    'similar_prompts': similar_prompts,
                    'count': len(similar_prompts)
                },
                status=status.HTTP_200_OK
            )
        except Exception as e:
            logger.error(f'Error finding similar prompts: {str(e)}')
            return Response(
                {'error': 'Failed to find similar prompts. Please try again.'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )