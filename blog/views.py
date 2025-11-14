#from django.shortcuts import render
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import BlogPost
from .serializers import BlogPostSerializer, BlogPostCreateSerializer
from .ai_service import generate_blog_content

@api_view(['GET', 'POST'])
def blog_post_list(request):
  """
  List all blog posts or create a new one
  """

  if request.method == 'GET':
    posts = BlogPost.objects.all()
    serializer = BlogPostSerializer(posts, many=True)
    return Response(serializer.data)
  
  elif request.method == 'POST':
    serializer = BlogPostCreateSerializer(data=request.data)
    if serializer.is_valid():
      title = serializer.validated_data['title']
      prompt = serializer.validated_data['prompt']
      media_url = serializer.validated_data.get('media_url', None)
      word_limit = serializer.validated_data.get('word_limit', 150)

      try:
        #for generating AI content
        ai_result = generate_blog_content(
          title=title,
          prompt=prompt,
          media_url=media_url,
          word_limit=word_limit
        )

        #Creating the blog post
        blog_post = BlogPost.objects.create(
          title=title,
          prompt=prompt,
          media_url=media_url,
          word_limit=word_limit,
          ai_content=ai_result['ai_content'],
          tags=ai_result['tags'],
          reading_time=ai_result['reading_time'],
          seo_meta_decription=ai_result['seo_meta_description'],
          word_count=ai_result['word_count']
        ) 

        response_serializer = BlogPostSerializer(blog_post)
        return Response(response_serializer.data, status=status.HTTP_201_CREATED)
            
      except Exception as e:
        return Response(
           {'error': f'Failed to generate content: {str(e)}'},
                    status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )
        
      return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET', 'PUT', 'DELETE'])
def blog_post_detail(request, pk):
  """
  Retrieve, update or delete a blog post
  """
  try:
    post = BlogPost.objects.get(pk=pk)
  except BlogPost.DoesNotExist:
    return Response(
       {'error': 'Blog post not found'},
            status=status.HTTP_404_NOT_FOUND
    )
    
  if request.method == 'GET':
      serializer = BlogPostSerializer(post)
      return Response(serializer.data)
    
  elif request.method == 'PUT':
      serializer = BlogPostCreateSerializer(data=request.data)
      if serializer.is_valid():
          title = serializer.validated_data['title']
          prompt = serializer.validated_data['prompt']
          media_url = serializer.validated_data.get('media_url', None)
          word_limit = serializer.validated_data.get('word_limit', 150)
            
          try:
                # Regenerate AI content
                ai_result = generate_blog_content(
                   title=title,
                   prompt=prompt,
                   media_url=media_url,
                   word_limit=word_limit
                )
                
                # Update blog post
                post.title = title
                post.prompt = prompt
                post.media_url = media_url
                post.word_limit = word_limit
                post.ai_content = ai_result['ai_content']
                post.tags = ai_result['tags']
                post.reading_time = ai_result['reading_time']
                post.seo_meta_description = ai_result['seo_meta_description']
                post.word_count = ai_result['word_count']
                post.save()
                
                response_serializer = BlogPostSerializer(post)
                return Response(response_serializer.data)
            
          except Exception as e:
             return Response(
                {'error': f'Failed to update content: {str(e)}'},
                   status=status.HTTP_500_INTERNAL_SERVER_ERROR
              )
        
      return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
  elif request.method == 'DELETE':
    post.delete()
    return Response(
       {'message': 'Blog post deleted successfully'},
       status=status.HTTP_204_NO_CONTENT
    )