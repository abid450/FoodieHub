from rest_framework import serializers
from .models import *


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        models = Category
        fields = ['id', 'name', 'slug', 'image', 'is_active']



class ProductSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source='category.name', read_only=True)
    available_stock = serializers.IntegerField(read_only=True)
    
    class Meta:
        model = Product
        fields = ['id', 'name', 'category_name', 
                  'price', 'available_stock', 'is_active', 'is_featured', 'image', 'created_at']
        
        read_only_fields = ['id', 'slug', 'created_at', 'updated_at', 'available_stock']
