from django.db import models

# Create your models here.
class BlogPost(models.Model):
  title = models.CharField(max_length=50)
  prompt = models.CharField(max_length=200)
  media_url = models.URLField(blank=True, null=True)
  word_limit = models.IntegerField(default=150)
  ai_content = models.TextField()
  tags = models.JSONField(default=list)
  reading_time =models.CharField(max_length=20)
  seo_meta_description = models.ChatField(max_length=160)
  word_count = models.IntegerField()
  created_at = models.DateTimeField(auto_now_add=True)
  Updated_at =models.DateTimeField(auto_now=True)

  def __str__(self):
    return self.title
  
  class Meta:
    ordering = ['-created_At']