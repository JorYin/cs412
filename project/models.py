# File: models.py
# Author: Jordan Yin (jordany@bu.edu), 12/1/2026
# Description: Database model definitions for final project.

from django.db import models
from django.contrib.auth.models import User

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
    overall_score = models.FloatField(default=10.0)
    image = models.ImageField(blank=True)
    def __str__(self):
        '''Return a string representation of this StudySpot object.'''
        tag_names = ", ".join(self.tags.values_list("name", flat=True))
        if tag_names:
            return f"{self.name} [{tag_names}]"
        return self.name


class UserRanking(models.Model):
    '''Encapsulate a user's ranking and score for a visited StudySpot.'''

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    study_spot = models.ForeignKey(StudySpot, on_delete=models.CASCADE)
    rank_position = models.IntegerField()
    score = models.FloatField()
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        '''Return a string representation of this Ranking object.'''
        return f"{self.user.username}: #{self.rank_position} {self.study_spot.name} ({self.score})"


class UserSavedSpot(models.Model):
    '''Encapsulate a StudySpot saved to a user's personal list.'''

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    study_spot = models.ForeignKey(StudySpot, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        '''Return a string representation of this SavedSpot object.'''
        return f"{self.user.username} saved {self.study_spot.name}"
