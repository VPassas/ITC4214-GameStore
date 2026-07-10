"""Models for the pages app.

ContactMessage: a message a visitor sends through the Contact form. The owner reads and manages these in the Django admin panel.
"""
from django.db import models


class ContactMessage(models.Model):
    """one message submitted through the Contact page"""
    name = models.CharField(max_length=200)
    email = models.EmailField()
    subject = models.CharField(max_length=200)
    message = models.TextField()
    handled = models.BooleanField(default=False)  # owner ticks this once they have replied
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]  # newest messages first

    def __str__(self):
        return f"{self.subject} - {self.name}"
