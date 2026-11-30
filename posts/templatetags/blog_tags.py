from django import template
from ..models import Post

register = template.Library()


@register.filter
def read_time(text):
    minutes = len(text.split()) // 200 + 1
    return f'{minutes} мин чтения'


@register.simple_tag
def posts_count():
    return Post.objects.count()