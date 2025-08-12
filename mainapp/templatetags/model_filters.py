from django import template

register = template.Library()

@register.filter
def model_name(obj):
    """Return the model name of an object."""
    try:
        return obj._meta.model_name
    except AttributeError:
        return ''

@register.filter
def model_type(obj):
    """Return the model type (class name) of an object."""
    try:
        return obj.__class__.__name__.lower()
    except AttributeError:
        return ''
