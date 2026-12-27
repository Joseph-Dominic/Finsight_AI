from django.db import models


class SavingsScheme(models.Model):
    """Admin-managed catalogue of verified Indian savings schemes."""

    name = models.CharField(max_length=150, unique=True)
    short_description = models.TextField()
    eligibility = models.TextField()
    important_conditions = models.TextField()
    official_website_url = models.URLField(max_length=300)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name