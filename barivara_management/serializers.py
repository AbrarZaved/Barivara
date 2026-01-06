from rest_framework import serializers
from .models import home

class HomeSerializer(serializers.ModelSerializer):
    user = serializers.CharField(source='user.name', read_only=True)
    class Meta:
        model = home
        fields = ['id', 'title', 'home_type', 'location', 'price', 'description', 'image1', 'bedrooms', 'bathrooms', 'amenities', 'area', 'power_backup', 'discount', 'video', 'floor_number', 'user', 'slug']

