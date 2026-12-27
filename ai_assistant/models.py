from django.contrib.auth.models import User
from django.db import models


class ChatMessage(models.Model):
    """Stores each user's AI personal finance chatbot conversation history."""

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='chat_messages',
    )
    user_message = models.TextField()
    bot_response = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f"{self.user.username} ({self.created_at:%Y-%m-%d %H:%M})"