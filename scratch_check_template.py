import os
import django
from django.conf import settings
from django.template import Template, Context, TemplateSyntaxError

# Minimum settings for Django template engine
if not settings.configured:
    settings.configure(
        TEMPLATES=[{
            'BACKEND': 'django.template.backends.django.DjangoTemplates',
            'DIRS': [os.path.join(os.getcwd(), 'gallery', 'templates')],
        }]
    )
    django.setup()

def check_template(template_path):
    try:
        with open(template_path, 'r', encoding='utf-8') as f:
            content = f.read()
        Template(content)
        print(f"OK: {template_path}")
    except TemplateSyntaxError as e:
        print(f"SYNTAX ERROR in {template_path}: {e}")
    except Exception as e:
        print(f"ERROR in {template_path}: {e}")

check_template('gallery/templates/gallery/album_detail.html')
