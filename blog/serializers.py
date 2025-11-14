from rest_framework import serializers
from .models import BlogPost

class BlogPostSerializer(serializers.ModelSerializer):
  class Meta:
    model = BlogPost
    fields = ['id', 'title', 'prompt', 'media_url', 'word_limit', 'ai_content', 'tags', 'reading_time', 'seo_meta_description', 'word_count', 'created_at', 'updated_at']
    Read_only_fields = ['id', 'ai_content', 'tags', 'reading_time', 'seo_meta_Description', 'word_count', 'created_at', 'updated_at']


class BlogPostCreateSerializer(serializers.Serializer):
  title = serializers.CharField(max_length=50)
  prompt = serializers.CharField(max_length=200)
  media_url = serializers.URLField(required=False, allow_blank=True)
  word_limit = serializers.IntegerField(default=150, min_value=50, max_value=1000)
