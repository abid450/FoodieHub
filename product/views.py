# apps/products/views.py
from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.core.cache import cache
from django.utils.text import slugify
from .models import Product
from .serializers import ProductSerializer

class ProductViewSet(viewsets.ModelViewSet):
    serializer_class = ProductSerializer
    permission_classes = [IsAuthenticated]
    lookup_field = 'slug'
    
    def get_queryset(self):
        if self.request.user.is_staff:
            return Product.objects.all().select_related('category')
        return Product.objects.filter(is_active=True).select_related('category')
    
    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsAuthenticated()]  # শুধু লগইন করা ইউজার
        return [AllowAny()]  # সবাই দেখতে পারে
    
    def perform_create(self, serializer):
        """পণ্য তৈরি করার সময় slug auto-generate"""
        slug = slugify(serializer.validated_data.get('name'))
        
        # Unique slug তৈরি করুন
        original_slug = slug
        counter = 1
        while Product.objects.filter(slug=slug).exists():
            slug = f"{original_slug}-{counter}"
            counter += 1
        
        serializer.save(slug=slug)
        cache.delete_pattern('product_list_*')
    
    def create(self, request, *args, **kwargs):
        """নতুন পণ্য তৈরি"""
        if not request.user.is_staff:
            return Response({
                'status': 'error',
                'message': 'You do not have permission to create products'
            }, status=status.HTTP_403_FORBIDDEN)
        
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        
        return Response({
            'status': 'success',
            'message': 'Product created successfully',
            'data': serializer.data
        }, status=status.HTTP_201_CREATED)
    
    def list(self, request, *args, **kwargs):
        """পণ্যের তালিকা"""
        cache_key = f"product_list_{request.GET.urlencode()}"
        cached_data = cache.get(cache_key)
        
        if cached_data:
            return Response(cached_data)
        
        response = super().list(request, *args, **kwargs)
        cache.set(cache_key, response.data, 300)
        return response
    
    def retrieve(self, request, *args, **kwargs):
        """একটি পণ্য দেখতে"""
        cache_key = f"product_detail_{self.kwargs.get('slug')}"
        cached_data = cache.get(cache_key)
        
        if cached_data:
            return Response(cached_data)
        
        response = super().retrieve(request, *args, **kwargs)
        cache.set(cache_key, response.data, 600)
        return response
    
    def update(self, request, *args, **kwargs):
        """পণ্য আপডেট"""
        if not request.user.is_staff:
            return Response({
                'status': 'error',
                'message': 'You do not permission to update products'
            }, status=status.HTTP_403_FORBIDDEN)
        
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        
        # ক্যাশ ক্লিয়ার করুন
        cache.delete(f"product_detail_{instance.slug}")
        cache.delete_pattern('product_list_*')
        
        return Response({
            'status': 'success',
            'message': 'Product updated successfully',
            'data': serializer.data
        })
    
    def destroy(self, request, *args, **kwargs):
        """পণ্য ডিলিট"""
        if not request.user.is_staff:
            return Response({
                'status': 'error',
                'message': 'You do not have permission to delete products'
            }, status=status.HTTP_403_FORBIDDEN)
        
        instance = self.get_object()
        instance.delete()
        
        cache.delete(f"product_detail_{instance.slug}")
        cache.delete_pattern('product_list_*')
        
        return Response({
            'status': 'success',
            'message': 'Product deleted successfully'
        }, status=status.HTTP_204_NO_CONTENT)