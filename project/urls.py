# File: urls.py
# Author: Jordan Yin (jordany@bu.edu), 12/2/2026
# Description: URL pattern routing configuration mapping URL endpoints to class-based views for the project app.

from django.urls import path
from .views import *
from django.views.generic import TemplateView
from django.contrib.auth import views as auth_views 

urlpatterns = [
  # Basic Pages
  path('', TemplateView.as_view(template_name='project/home.html'), name='project_home'),

  # Authentication & Account Creation
  path('login/', auth_views.LoginView.as_view(template_name='project/login.html', next_page='project_home'), name='project_login'),
  path('logout/', auth_views.LogoutView.as_view(next_page='project_logout_confirmation'), name='project_logout'),
  path('logout_confirmation/', TemplateView.as_view(template_name='project/logged_out.html'), name='project_logout_confirmation'),
  path('create_profile/', CreateProfileView.as_view(), name='project_create_profile'),

  # Protected URLs that require login
  path('search/', SearchView.as_view(), name='project_search'),
]