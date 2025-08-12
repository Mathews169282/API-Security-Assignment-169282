from django.db import migrations
from django.utils.text import slugify


def set_default_slugs(apps, schema_editor):
    """Set default slugs for existing posts based on their titles."""
    Post = apps.get_model('mainapp', 'Post')
    for post in Post.objects.all():
        if not post.slug:
            post.slug = slugify(post.title)
            post.save(update_fields=['slug'])


class Migration(migrations.Migration):

    dependencies = [
        ('mainapp', '0002_post_slug'),
    ]

    operations = [
        migrations.RunPython(set_default_slugs, migrations.RunPython.noop),
    ]
