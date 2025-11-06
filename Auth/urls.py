from django.urls import path
from . import views
from rest_framework.routers import DefaultRouter
from django.urls import include
from rest_framework_simplejwt.views import TokenRefreshView


router = DefaultRouter()
router.register(r'events', views.EventViewSet, basename='events')

urlpatterns = [
    path('signup/', views.UserRegistrationView.as_view(), name='signup'),
    path('signin/', views.UserSignInView.as_view(),name='signin'),  
    path('verify-email/', views.VerifyEmailView.as_view(), name='verify-email'), 
    path('refresh/', TokenRefreshView.as_view(), name="refresh_token"),
    path('', include(router.urls)),
]
