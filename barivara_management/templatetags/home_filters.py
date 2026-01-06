from django import template

register = template.Library()


@register.filter
def get_home_type_display(value):
    """Convert home_type value to human readable format"""
    home_type_choices = {
        "family_rent": "Family Rent",
        "student_rent": "Student Rent",
        "sale": "Sale",
        "studio_apartment": "Studio Apartment",
        "others": "Others",
    }
    return home_type_choices.get(value, value.replace("_", " ").title())


@register.filter
def split(value, delimiter):
    """Split a string by the given delimiter"""
    if not value:
        return []
    return value.split(delimiter)


@register.filter
def get_item(dictionary, key):
    """Get an item from a dictionary using a key"""
    if not dictionary:
        return None
    return dictionary.get(key)


@register.filter
def mul(value, arg):
    """Multiply the value by the argument"""
    try:
        return float(value) * float(arg)
    except (ValueError, TypeError):
        return 0
