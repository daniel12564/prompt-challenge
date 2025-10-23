from rest_framework import serializers
from prompts.models import Prompt


class PromptCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Prompt
        fields = ('prompt',)
        
    def create(self, validated_data):
        validated_data['user'] = self.context['request'].user
        return super().create(validated_data)


class PromptSerializer(serializers.ModelSerializer):
    class Meta:
        model = Prompt
        fields = ('id', 'prompt', 'response', 'created_at', 'updated_at')
        read_only_fields = ('id', 'response', 'created_at', 'updated_at')


