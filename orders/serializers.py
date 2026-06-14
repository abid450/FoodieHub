from rest_framework import serializers
from .models import Cart, CartItem, Order, OrderItem

class CartItemSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.name', read_only=True)
    product_price = serializers.DecimalField(source='product.price', read_only=True, max_digits=10, decimal_places=2)
    product_image = serializers.SerializerMethodField()
    total_price = serializers.SerializerMethodField()    

    class Meta:
        model = CartItem
        fields = ['id', 'product', 'product_name', 'product_price',  'product_image',  'quantity', 'total_price']

    def get_total_price(self, obj):
        return obj.quantity * obj.product.price
    

    def get_product_image(self, obj):
        if obj.product.image:
            return obj.product.image.url
        return None
    

class CartSerializer(serializers.ModelSerializer):
    items = CartItemSerializer(many=True, read_only=True)
    total_price = serializers.DecimalField(read_only=True, max_digits=10, decimal_places=2)
    total_items = serializers.IntegerField(read_only=True)
    
    class Meta:
        model = Cart
        fields = ['id', 'items', 'total_price', 'total_items']

    def get_total_price(self, obj):
        return sum(item.quantity * item.product.price for item in obj.items.all())
    
    def get_total_items(self, obj):
        return sum(item.quantity for item in obj.items.all())

class CheckoutSerializer(serializers.Serializer):
    shipping_name = serializers.CharField(max_length=100)
    shipping_phone = serializers.CharField(max_length=20)
    shipping_address = serializers.CharField()
    shipping_city = serializers.CharField(max_length=50)
    shipping_postal_code = serializers.CharField(max_length=20, required=False, allow_blank=True)
    payment_method = serializers.CharField(max_length=50, required=True)
    notes = serializers.CharField(required=False, allow_blank=True)

    def validate_payment_method(self, value):
        valid_methods = ['bkash', 'nagad', 'card', 'rocket', 'stripe']
        if value.lower() not in valid_methods:
            raise serializers.ValidationError(f"Invalid payment method. Choose from: {', '.join(valid_methods)}")
        return value.lower()

class OrderSerializer(serializers.ModelSerializer):
    items = CartItemSerializer(many=True, read_only=True)
    total_amount_display = serializers.SerializerMethodField() 
    
    class Meta:
        model = Order
        fields = [

            'id', 'order_number', 'subtotal', 'tax_amount', 
            'shipping_cost', 'discount_amount', 'total_amount', 'total_amount_display',
            'status', 'payment_status', 'payment_method', 'transaction_id',
            'shipping_name', 'shipping_phone', 'shipping_address', 'shipping_city', 'shipping_postal_code',
            'notes', 'items', 'created_at', 'updated_at',
            'paid_at', 'shipped_at', 'delivered_at'
        ]

        read_only_fields = [
            'id', 'order_number', 'subtotal', 'tax_amount', 
            'shipping_cost', 'discount_amount', 'total_amount',
            'created_at', 'updated_at', 'paid_at', 'shipped_at', 'delivered_at', 'items'
        ]


    
    def get_total_amount_display(self, obj):
        return f"৳{obj.total_amount}"


class OrderCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating orders (admin only)"""
    class Meta:
        model = Order
        fields =  ['user', 'shipping_name', 'shipping_phone', 'shipping_address', 
                  'shipping_city', 'shipping_postal_code', 'payment_method', 'notes']