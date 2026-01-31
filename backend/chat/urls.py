"""Chat app URLs"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ConversationViewSet, APIConfigurationViewSet, send_message

router = DefaultRouter()
router.register('conversations', ConversationViewSet, basename='conversation')
router.register('api-configs', APIConfigurationViewSet, basename='api-config')

urlpatterns = [
    path('', include(router.urls)),
    path('send/', send_message, name='send_message'),
]
