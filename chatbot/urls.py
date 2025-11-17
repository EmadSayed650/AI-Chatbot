from django.urls import path
from .views import chat_view, home_view

urlpatterns = [
    path('', home_view),
    path('api/chat/', chat_view, name='chat_api'),
]
