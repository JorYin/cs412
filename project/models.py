# File: models.py
# Author: Jordan Yin (jordany@bu.edu), 12/8/2026
# Description: Database model definitions for final project.

from django.db import models
from django.contrib.auth.models import User

class Profile(models.Model):
    '''Extend Django's built-in User with app-specific profile data.'''

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="project_profiles")
    bio = models.TextField(blank=True)
    profile_picture = models.URLField(blank=True)

    def __str__(self):
        '''Return a string representation of this Profile object.'''
        return f"Profile for {self.user.username}"

    def get_saved_spots(self):
        '''Return UserSavedSpot objects for this profile, alpha sort by study spot.'''
        return UserSavedSpot.objects.filter(profile=self).order_by("study_spot")

    def get_rankings(self):
        '''Return this profile's rankings ordered from highest score to lowest.'''
        return UserRanking.objects.filter(profile=self).order_by("-score")

class Tag(models.Model):
    '''Encapsulate a filterable tag for a StudySpot (e.g., free entry, outlets).'''

    name = models.TextField(unique=True, blank=False)

    def __str__(self):
        '''Return a string representation of this Tag object.'''
        return self.name

class StudySpot(models.Model):
    '''Encapsulate a study location in the crowdsourced directory.'''

    name = models.TextField(blank=False)
    address = models.TextField(blank=False)
    google_maps_url = models.TextField(blank=False)
    tags = models.ManyToManyField(Tag, related_name="study_spots", blank=True)
    overall_score = models.FloatField(default=0.00)
    image = models.URLField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        '''Return a string representation of this StudySpot object.'''
        return self.name

class UserRanking(models.Model):
    '''Encapsulate a user's ranking and score for a visited StudySpot.'''

    profile = models.ForeignKey(Profile, on_delete=models.CASCADE)
    study_spot = models.ForeignKey(StudySpot, on_delete=models.CASCADE)
    score = models.FloatField()
    comment = models.TextField(blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        '''Return a string representation of this Ranking object.'''
        return f"{self.profile.user.username}: {self.study_spot.name} ({self.score})"

class UserSavedSpot(models.Model):
    '''Encapsulate a StudySpot saved to a user's personal list.'''

    profile = models.ForeignKey(Profile, on_delete=models.CASCADE)
    study_spot = models.ForeignKey(StudySpot, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        '''Return a string representation of this SavedSpot object.'''
        return f"{self.profile.user.username} saved {self.study_spot.name}"
