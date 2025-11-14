from openai import OpenAI
from decouple import config
import json

client = OpenAI(api_key=config(''))

def gen_blog_content(title, prompt, media_url=None, word_limit=150):
  """Generate blog content using OpenAI, with optional image/video analysis"""

  #analyse media before everything, if uploaded
  media_description = ""
  if media_url:
    try:
      vision_response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{
          "role":"user",
          "content": [
            {
              "type": "text",
              "text": "Describe what you see in this image/video in 2-3 sentences. Focus on key visual elements, mood, and context."
            },
            {
              "type": "image_url",
              "image_url": {"url": media_url}
            }
          ]
        }],
        max_tokens=150
      )
      media_description = vision_response.choices[0].message.content.strip()
    except Exception as e:
      media_description = "(Media analysis unavailable)"

  if media_description:
    content_prompt = f"""Write a blog post about: {title}

Requirements: {prompt}

Visual Context: {media_description}

Write exactly {word_limit} words. Incorporate the visual context naturally into the content. Make it informative and engaging."""
  else:
    content_prompt = f"""Write a blog post about: {title}

Requirements: {prompt}

Write exactly {word_limit} words. Make it informative and engaging."""
  
  max_tokens_for_content = int(word_limit * 1.5)

  response = client.chat.completions.create(
    model="gpt-3.5-turbo",
      messages=[
            {"role": "system", "content": "You are a professional blog writer."},
            {"role": "user", "content": content_prompt}
      ],
      max_tokens=max_tokens_for_content,
      temperature=0.7
  )
    
  ai_content = response.choices[0].message.content.strip()
  word_count = len(ai_content.split())
    
    # Generate tags
  tags_prompt = f"""Based on this blog post about "{title}", generate 4 relevant tags/keywords.
Return ONLY a JSON array of strings, like: ["tag1", "tag2", "tag3", "tag4"]

Content: {ai_content[:200]}"""

  tags_response = client.chat.completions.create(
      model="gpt-3.5-turbo",
      messages=[
            {"role": "system", "content": "You return only JSON arrays."},
            {"role": "user", "content": tags_prompt}
      ],
      max_tokens=50,
      temperature=0.5
  )
    
  try:
      tags = json.loads(tags_response.choices[0].message.content.strip())
  except:
      tags = ["Blog", "Article", title.split()[0] if title.split() else "Content"]
    
    # Generate SEO meta description
  seo_prompt = f"""Write a compelling SEO meta description (maximum 150 characters) for this blog post:

Title: {title}
Content preview: {ai_content[:100]}

Return ONLY the meta description text, nothing else."""

  seo_response = client.chat.completions.create(
      model="gpt-3.5-turbo",
      messages=[
         {"role": "system", "content": "You write SEO meta descriptions."},
         {"role": "user", "content": seo_prompt}
      ],
      max_tokens=60,
      temperature=0.6
    )
    
  seo_meta = seo_response.choices[0].message.content.strip()[:160]
    
    # Calculate reading time (average 200 words per minute)
  reading_time = f"{max(1, round(word_count / 200))} min read"
    
  return {
     'ai_content': ai_content,
      'tags': tags,
      'reading_time': reading_time,
      'seo_meta_description': seo_meta,
      'word_count': word_count
  }  