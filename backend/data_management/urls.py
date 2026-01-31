from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import UserDirectoryViewSet, UserFileViewSet, ExecutionSpaceViewSet

router = DefaultRouter()
router.register(r'directories', UserDirectoryViewSet, basename='directory')
router.register(r'files', UserFileViewSet, basename='file')
router.register(r'execution-spaces', ExecutionSpaceViewSet, basename='execution-space')

urlpatterns = [
    path('', include(router.urls)),
]
