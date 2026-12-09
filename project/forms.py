# File: forms.py
# Author: Jordan Yin (jordany@bu.edu), 12/8/2026
# Description: Forms for creating and updating user profiles in project.

from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import *

class CreateUserForm(UserCreationForm):
    """Collect username and password for a new Django User."""

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ["username"]

class CreateProfileForm(forms.ModelForm):
    """Collect app-specific profile fields for a new Profile."""

    class Meta:
        model = Profile
        fields = ["bio", "profile_picture"]

class UpdateProfileForm(forms.ModelForm):
    """Update bio and profile picture for an existing Profile."""

    class Meta:
        model = Profile
        fields = ["bio", "profile_picture"]

class CreateRatingForm(forms.ModelForm):
    """Collect rating specific fields for new rating"""

    score = forms.FloatField(
        max_value=10,
        widget=forms.NumberInput(attrs={"max": "10"}),
    )
    comment = forms.CharField(
        label="What do you like about this study spot?",
        required=False,
        widget=forms.Textarea(attrs={"rows": 4}),
    )

    class Meta:
        model = UserRanking
        fields = ["score", "comment"]

class UpdateRatingForm(CreateRatingForm):
    """Collect score and comment changes for an existing rating."""