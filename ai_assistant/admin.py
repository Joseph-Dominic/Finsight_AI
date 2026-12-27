from django.contrib import admin
from .models import ChatMessage


@admin.register(ChatMessage)
class ChatMessageAdmin(admin.ModelAdmin):
    list_display = ('user', 'short_question', 'created_at')
    list_filter = ('user', 'created_at')
    search_fields = ('user_message', 'bot_response')

    @admin.display(description='User Question')
    def short_question(self, obj):
        return obj.user_message[:60]