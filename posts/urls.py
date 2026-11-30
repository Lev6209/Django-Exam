from django.urls import path, re_path

from . import views

from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

app_name = 'posts'

urlpatterns = [
    re_path(r'^posts/$', views.post_list, name='posts'),
    re_path(r'^posts/(?P<post_id>\d+)/comments/$',views.CommentsView.as_view(),name='comments'),
    
    path('api/users/', views.api_users, name='api_users'),
    path('api/users/<int:user_id>/', views.api_users, name='api_user'),

    path('api/token/', TokenObtainPairView.as_view(), name='token'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
]