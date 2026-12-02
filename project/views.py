from django.shortcuts import render

# Generic Imports
from django.views.generic import DetailView, ListView, CreateView, UpdateView, DeleteView, TemplateView
from django.urls import reverse

# Data Imports
from .models import *
from .forms import *

# Auth
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login
from django.contrib.auth import authenticate
from django.core.exceptions import PermissionDenied
from django.contrib.auth.models import User

class LoginRequiredView(LoginRequiredMixin, ListView):
    """View that requires the user to be logged in."""
    def get_login_url(self):
        return reverse('project_login')

class CreateProfileView(CreateView):
  """Create a Django User and its associated Profile."""

  model = Profile
  form_class = CreateProfileForm
  template_name = 'project/create_profile_form.html'

  def get_context_data(self, **kwargs):
    """Add the Django UserCreationForm to the profile form context."""
    context = super().get_context_data(**kwargs)
    context['user_form'] = getattr(
      self,
      'user_form',
      UserCreationForm(self.request.POST or None)
    )
    return context
  
  def form_valid(self, form):
    """Create the User, log them in, and attach them to the Profile."""
    user_form = UserCreationForm(self.request.POST)

    if not user_form.is_valid():
      return self.form_invalid(form)

    user = user_form.save()

    login(self.request, user, backend='django.contrib.auth.backends.ModelBackend')

    form.instance.user = user

    return super().form_valid(form)
  
  def get_success_url(self):
      """Send a newly registered user to the project home page."""
      return reverse('project_home')