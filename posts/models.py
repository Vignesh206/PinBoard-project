from django.contrib.auth.models import User
from django.db import models
from django.urls import reverse


class Post(models.Model):
    CATEGORY_CHOICES = [
        ('anime', 'Anime'),
        ('art', 'Art'),
        ('fashion', 'Fashion'),
        ('food', 'Food'),
        ('home', 'Home Decor'),
        ('travel', 'Travel'),
        ('nature', 'Nature'),
        ('technology', 'Technology'),
        ('other', 'Other'),
    ]

    title = models.CharField(max_length=120)
    description = models.TextField(blank=True)
    category = models.CharField(max_length=30, choices=CATEGORY_CHOICES, default='other')
    image = models.ImageField(upload_to='posts/')
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='posts')
    likes = models.ManyToManyField(User, blank=True, related_name='liked_posts')
    saved_by = models.ManyToManyField(User, blank=True, related_name='saved_posts')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse('posts:detail', kwargs={'pk': self.pk})

    @property
    def like_count(self):
        return self.likes.count()
