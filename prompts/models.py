import json
import numpy as np
from django.db import models
from django.contrib.auth.models import User


class Prompt(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='prompts')
    prompt = models.TextField()
    response = models.TextField()
    embedding = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'Prompt {self.id} by {self.user.username}'

    def set_embedding(self, embedding_vector: np.ndarray):
        self.embedding = json.dumps(embedding_vector.tolist())

    def get_embedding(self):
        if self.embedding:
            return json.loads(self.embedding)
        return None
