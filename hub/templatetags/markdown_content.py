import bleach,markdown
from django import template
from django.utils.safestring import mark_safe
register=template.Library()
@register.filter
def safe_markdown(value):
    html=markdown.markdown(value or '',extensions=['fenced_code','tables'])
    cleaned=bleach.clean(html,tags=['p','br','h1','h2','h3','h4','ul','ol','li','pre','code','strong','em','blockquote','a','table','thead','tbody','tr','th','td','hr'],attributes={'a':['href','title'],'code':['class']},protocols=['https','http','mailto'],strip=True)
    return mark_safe(cleaned)
