# File: views.py
# Author: Jordan Yin (jordany@bu.edu), 12/8/2026
# Description: Define views for study-spot search, ratings, profiles, and saved spots.

from django.shortcuts import get_object_or_404, render, redirect

# Generic Imports
from django.views import View
from django.views.generic import DetailView, ListView, CreateView, UpdateView, DeleteView
from django.urls import reverse

# Data Imports
from .models import *
from .forms import *

# Auth
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login

def update_study_spot_score(study_spot):
  """Recalculate a study spot's score from its user ratings."""
  ratings = list(
    UserRanking.objects.filter(
      study_spot=study_spot
    ).values_list('score', flat=True)
  )
  
  # Cache the average on the spot because search cards and the leaderboard use it.
  if len(ratings) == 0:
    study_spot.overall_score = 0
  else:
    study_spot.overall_score = sum(ratings) / len(ratings)
  
  study_spot.save(update_fields=['overall_score'])

# Shared View Classes
class ProjectLoginRequiredMixin(LoginRequiredMixin):
    """View that requires the user to be logged in."""
    def get_login_url(self):
        return redirect('project_login')

# Create Profile View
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
    # Account credentials belong to Django's User model, separate from Profile.
    user_form = UserCreationForm(self.request.POST)

    if not user_form.is_valid():
      return self.form_invalid(form)

    user = user_form.save()

    # Sign in the new account immediately after registration.
    login(self.request, user, backend='django.contrib.auth.backends.ModelBackend')

    # Link the app-specific profile to the newly created account.
    form.instance.user = user

    return super().form_valid(form)
  
  def get_success_url(self):
      """Send a newly registered user to the study spot search page."""
      return reverse('project_search')

# Search Page View
class SearchView(ProjectLoginRequiredMixin, ListView):
  """Search study spot by names and filter by tags"""
  
  model = StudySpot
  template_name = 'project/search.html'
    
  def dispatch(self, request, *args, **kwargs):
    """Display the search form until a query or tag filter is submitted."""

    query = self.request.GET.get('query')
    selected_tags = request.GET.getlist('tags')

    if query is None and not selected_tags:
      # Avoid showing every spot on the initial visit; the landing page shows recent spots.
      return render(
          request,
          'project/search.html',
          {
            'tags': Tag.objects.all(),
            'query': "",
            'selected_tags': [],
            'recent_spots': StudySpot.objects.order_by('-created_at')[:3],
            'all_spots': StudySpot.objects.order_by('name'),
          }
      )
      
    return super().dispatch(request, *args, **kwargs)
    
  def get_queryset(self):
    """Return study spots matching the name query and selected tags."""

    queryset = StudySpot.objects.all()
    query = self.request.GET.get('query').strip()
    selected_tags = self.request.GET.getlist('tags')

    if query:
      queryset = queryset.filter(name__contains=query)

    # Chaining filters means a result must match every selected tag.
    for tag_id in selected_tags:
      queryset = queryset.filter(tags__pk=tag_id)

    return queryset
    
  def get_context_data(self, **kwargs):
    """Add the tags to the context."""
    
    query = self.request.GET.get('query').strip()
    available_tags = Tag.objects.all()
    
    context = super().get_context_data(**kwargs)
    context['tags'] = available_tags
    context['query'] = query
    context['selected_tags'] = self.request.GET.getlist('tags')
    # Recommendations stay independent of the current search filters.
    context['recent_spots'] = StudySpot.objects.order_by('-created_at')[:3]
    context['all_spots'] = StudySpot.objects.order_by('name')

    return context
  
# Detailed view for cafe
class StudySpotDetailView(DetailView):
  """Display the details of a study spot."""
  
  model = StudySpot
  template_name = 'project/study_spot.html'
  context_object_name = 'study_spot'
  
  def get_context_data(self, **kwargs):
    context = super().get_context_data(**kwargs)
    # The detail page shows all ratings and whether the current user rated or saved this spot.
    context["ratings"] = UserRanking.objects.filter(study_spot=self.object)
    # Count distinct profiles so duplicate rating rows do not inflate the people count.
    context["rating_count"] = context["ratings"].values("profile_id").distinct().count()
    context["is_rated"] = False
    
    if self.request.user.is_authenticated:
      logged_in_profile = Profile.objects.get(user=self.request.user)
      context["is_rated"] = UserRanking.objects.filter(
        study_spot=self.object,
        profile=logged_in_profile,
      ).exists()

      # Match both the displayed post and the logged-in profile.
      context['is_saved'] = UserSavedSpot.objects.filter(
        profile=logged_in_profile,
        study_spot=self.object,
      ).exists()
    
    return context

# Delete rating
class DeleteStudySpotRatingView(ProjectLoginRequiredMixin, DeleteView):
  """Confirm and delete the current user's rating for a study spot."""

  model = UserRanking
  template_name = 'project/delete_study_spot_rating.html'
  context_object_name = 'user_ranking'

  def dispatch(self, request, *args, **kwargs):
    if not request.user.is_authenticated:
      return self.handle_no_permission()

    study_spot = StudySpot.objects.get(pk=kwargs['study_spot_pk'])
    if not self.get_queryset().filter(pk=kwargs['pk']).exists():
      # Keep the delete view scoped to the current user and return mismatches to the spot.
      return redirect('study_spot_detail', pk=study_spot.pk)

    return super().dispatch(request, *args, **kwargs)

  def get_queryset(self):
    # Restrict both the spot and owner so users can only delete their own ratings.
    return super().get_queryset().filter(
      study_spot_id=self.kwargs['study_spot_pk'],
      profile__user=self.request.user,
    )

  def form_valid(self, form):
    study_spot = self.object.study_spot
    response = super().form_valid(form)
    # Removing a rating changes the aggregate displayed elsewhere in the app.
    update_study_spot_score(study_spot)
    return response

  def get_success_url(self):
    return reverse(
      'study_spot_detail',
      kwargs={'pk': self.object.study_spot_id},
    )

# Create rating
class CreateStudySpotRatingView(ProjectLoginRequiredMixin, CreateView):
  """Create a rating for a study spot as the logged-in user."""

  form_class = CreateRatingForm
  template_name = 'project/create_study_spot_rating.html'
  
  def dispatch(self, request, *args, **kwargs):
    if not request.user.is_authenticated:
      return redirect('project_login')

    pk = self.kwargs['study_spot_pk']
    self.study_spot = StudySpot.objects.get(pk=pk)
    self.profile = Profile.objects.get(user=self.request.user)

    # The rating flow is create-only, so redirect users who already have a rating.
    already_rated = UserRanking.objects.filter(
        study_spot=self.study_spot,
        profile=self.profile
    ).exists()

    if already_rated:
      return redirect('study_spot_detail', pk=self.study_spot.pk)

    return super().dispatch(request, *args, **kwargs)

  def get_context_data(self, **kwargs):
    context = super().get_context_data(**kwargs)
    pk = self.kwargs['study_spot_pk']
    context['study_spot'] = StudySpot.objects.get(pk=pk)
    return context

  def form_valid(self, form):
    pk = self.kwargs['study_spot_pk']
    # Set the target and owner from the request context, not submitted form fields.
    form.instance.study_spot = StudySpot.objects.get(pk=pk)
    form.instance.profile = Profile.objects.get(user=self.request.user)
    response = super().form_valid(form)
    # Refresh the stored aggregate after adding the new rating.
    update_study_spot_score(self.object.study_spot)
    return response

  def get_success_url(self):
    return reverse(
      'study_spot_detail',
      kwargs={'pk': self.object.study_spot_id},
    )

# Update rating
class UpdateStudySpotRatingView(ProjectLoginRequiredMixin, UpdateView):
  """Edit the current user's score and comment for a study spot."""

  model = UserRanking
  form_class = UpdateRatingForm
  template_name = 'project/update_study_spot_rating.html'
  context_object_name = 'user_ranking'

  def get_queryset(self):
    # Scope the update route to the rating owner and the spot in the URL.
    return super().get_queryset().filter(
      study_spot_id=self.kwargs['study_spot_pk'],
      profile__user=self.request.user,
    )

  def form_valid(self, form):
    study_spot = self.object.study_spot
    response = super().form_valid(form)
    update_study_spot_score(study_spot)
    return response

  def get_success_url(self):
    return reverse(
      'study_spot_detail',
      kwargs={'pk': self.object.study_spot_id},
    )
    
# Save or unsave a study spot
class SaveStudySpotView(ProjectLoginRequiredMixin, View):
  """Toggle whether the current user's profile has saved a study spot."""

  def post(self, request, study_spot_pk):
    study_spot = get_object_or_404(StudySpot, pk=study_spot_pk)
    profile = Profile.objects.get(user=request.user)
    saved_spots = UserSavedSpot.objects.filter(
      profile=profile,
      study_spot=study_spot,
    )

    # The save button toggles this user's association with the selected spot.
    if saved_spots.exists():
      saved_spots.delete()
    else:
      UserSavedSpot.objects.create(
        profile=profile,
        study_spot=study_spot,
      )

    return redirect('study_spot_detail', pk=study_spot.pk)

# Profile detailed view
class ProfileDetailViewAuth(ProjectLoginRequiredMixin, DetailView):
  """Display detailed information for one user profile."""
  
  model = Profile
  template_name = 'project/show_profile.html'
  context_object_name = 'profile'

  def get_object(self):
    """Return the profile associated with the currently logged-in user."""
    return Profile.objects.get(user=self.request.user)

# Update profile
class UpdateProfileView(ProjectLoginRequiredMixin, UpdateView):
  """Display and process the form used to update a Profile."""
  
  model = Profile
  form_class = UpdateProfileForm
  template_name = 'project/update_profile_form.html'
  
  def get_object(self):
    """Return the profile associated with the currently logged-in user."""
    return Profile.objects.get(user=self.request.user)
  
  def form_valid(self, form):
      """Save a valid profile update."""
      return super().form_valid(form)

  def get_success_url(self):
    """Return to the profile page after saving changes."""
    return reverse('project_profile')

# Leaderboard
class LeaderboardView(ListView):
  """Show the three highest-rated study spots."""
  
  model = StudySpot
  template_name = 'project/leaderboard.html'
  
  def get_context_data(self, **kwargs):
    context = super().get_context_data(**kwargs)
    # Exclude unrated spots and deduplicate spots with multiple rating rows.
    context["top_three"] = StudySpot.objects.filter(
      userranking__isnull=False
    ).order_by("-overall_score").distinct()[:3]
    return context