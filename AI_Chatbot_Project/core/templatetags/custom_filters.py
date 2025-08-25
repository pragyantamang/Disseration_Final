from django import template

register = template.Library()

@register.filter
def split(value, arg):
    """
    Returns the value split by arg.
    Example: {{ value|split:" " }}
    """
    return value.split(arg)
