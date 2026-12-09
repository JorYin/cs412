# File: urls.py
# Author: Jordan Yin (jordany@bu.edu), 12/8/2026
# Description: URL pattern routing configuration mapping URL endpoints to class-based views for the project app.

from django.urls import path
from .views import *
from django.views.generic import RedirectView, TemplateView
from django.contrib.auth import views as auth_views 

urlpatterns = [
  # Open the app on the search page.
  path('', RedirectView.as_view(pattern_name='project_search'), name='project_home'),

  # Authentication & Account Creation
  path('login/', auth_views.LoginView.as_view(template_name='project/login.html', next_page='project_search'), name='project_login'),
  path('logout/', auth_views.LogoutView.as_view(next_page='project_logout_confirmation'), name='project_logout'),
  path('logout_confirmation/', TemplateView.as_view(template_name='project/logged_out.html'), name='project_logout_confirmation'),
  path('create_profile/', CreateProfileView.as_view(), name='project_create_profile'),

  # Search
  path('search/', SearchView.as_view(), name='project_search'),
  path('leaderboard/', LeaderboardView.as_view(), name='project_leaderboard'),
  
  # Profile
  path('profile/update/', UpdateProfileView.as_view(), name='project_update_profile'),
  path('profile', ProfileDetailViewAuth.as_view(), name='project_profile'),

  # Study spots and ratings
  path('study_spot/<int:pk>/', StudySpotDetailView.as_view(), name='study_spot_detail'),
  path('study_spot/<int:study_spot_pk>/save/', SaveStudySpotView.as_view(), name='save_study_spot'),
  path('study_spot/<int:study_spot_pk>/ratings/create/', CreateStudySpotRatingView.as_view(),name='create_study_spot_rating',),
  path('study_spot/<int:study_spot_pk>/ratings/<int:pk>/update/', UpdateStudySpotRatingView.as_view(), name='update_study_spot_rating'),
  path('study_spot/<int:study_spot_pk>/ratings/<int:pk>/delete/', DeleteStudySpotRatingView.as_view(), name='delete_study_spot_rating',),
]