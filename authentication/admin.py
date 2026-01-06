from django.contrib import admin
from .models import User
from django.contrib.auth.models import Group as groups

admin.site.unregister(groups)
@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'email', 'phone', 'address')
    search_fields = ('name', 'email', 'phone')
    list_filter = ()
