from django.http import HttpResponse
from django.contrib.auth.views import LogoutView
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login
from django.urls import reverse_lazy
from django.shortcuts import get_object_or_404
from django.contrib.auth.models import User
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.views.generic import (CreateView,
                                  ListView,
                                  DetailView,
                                  UpdateView)
from .models import Profile


class CustomLogoutView(LogoutView):
    next_page = '/login/'


def get_cookie(request):
    value = request.COOKIES.get('my_cookie', 'Нет данных')
    return HttpResponse(value)


def set_cookie(request):
    response = HttpResponse('Cookie установлена')
    response.set_cookie('my_cookie', 'Hello Django')
    return response


def get_session(request):
    value = request.session.get('my_session', 'Нет данных')
    return HttpResponse(value)


def set_session(request):
    request.session['my_session'] = 'Hello Django'
    return HttpResponse('Session установлена')


class RegisterView(CreateView):
    form_class = UserCreationForm
    template_name = 'myauth/register.html'
    success_url = reverse_lazy('shopapp:products_list')

    def form_valid(self, form):
        response = super().form_valid(form)

        Profile.objects.get_or_create(user=self.object)
        login(self.request, self.object)

        return response


class AboutMeView(LoginRequiredMixin, UpdateView):
    model = Profile
    fields = ('avatar',)
    template_name = 'myauth/about-me.html'
    success_url = reverse_lazy('about_me')

    def get_object(self, queryset=None):
        return Profile.objects.get(user=self.request.user)


class UserListView(LoginRequiredMixin, ListView):
    model = User
    template_name = 'myauth/user-list.html'
    context_object_name = 'users'


class ProfileDetailView(LoginRequiredMixin, DetailView):
    model = Profile
    template_name = 'myauth/profile-detail.html'
    context_object_name = 'profile'

    def get_object(self, queryset=None):
        return get_object_or_404(
            Profile,
            user__pk=self.kwargs['pk']
        )


class ProfileUpdateView(
    LoginRequiredMixin,
    UserPassesTestMixin,
    UpdateView
):
    model = Profile
    fields = ['avatar', 'bio']
    template_name = 'myauth/profile-update.html'
    context_object_name = 'profile'

    def get_object(self, queryset=None):
        return get_object_or_404(
            Profile,
            user__pk=self.kwargs['pk']
        )

    def test_func(self):
        profile = self.get_object()

        return (
            self.request.user.is_staff
            or self.request.user == profile.user
        )

    def get_success_url(self):
        return reverse_lazy(
            'profile_detail',
            kwargs={'pk': self.object.user.pk}
        )
