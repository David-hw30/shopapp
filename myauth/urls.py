from django.urls import path
from django.contrib.auth.views import LoginView

from .views import (
    CustomLogoutView,
    get_cookie,
    set_cookie,
    get_session,
    set_session,
    RegisterView,
    AboutMeView,
    UserListView,
    ProfileDetailView,
    ProfileUpdateView,
)

urlpatterns = [
    path('login/', LoginView.as_view(
        template_name='myauth/login.html',
        redirect_authenticated_user=True
    ), name='login'),

    path('logout/', CustomLogoutView.as_view(), name='logout'),
    path('register/', RegisterView.as_view(), name='register'),
    path('get-cookie/', get_cookie, name='get_cookie'),
    path('set-cookie/', set_cookie, name='set_cookie'),
    path('get-session/', get_session, name='get_session'),
    path('set-session/', set_session, name='set_session'),
    path('about-me/', AboutMeView.as_view(), name='about_me'),
    path('users/', UserListView.as_view(), name='user_list'),
    path('users/<int:pk>/', ProfileDetailView.as_view(), name='profile_detail'),
    path('users/<int:pk>/edit/', ProfileUpdateView.as_view(), name='profile_update'),
]
