from django.shortcuts import render

# Create your views here.
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.permissions import AllowAny
from django.db import transaction
from django.core.cache import cache
from .models import Cart, CartItem, Order, OrderItem
from .serializers import CartSerializer, CheckoutSerializer, OrderSerializer
from accounts.tasks import send_order_confirmation_email
from product.models import Product
from decimal import Decimal
import logging

logger = logging.getLogger(__name__)


class CartViewSet(viewsets.GenericViewSet):
    serializer_class = CartSerializer
    permission_classes = [AllowAny]
    
    def get_cart(self, request):
        cart, _ = Cart.objects.get_or_create(user=request.user)
        return cart
    
    def list(self, request):
        cart = self.get_cart(request)
        serializer = self.get_serializer(cart)
        cache_key = f'cart_{request.user.id}'
        cache.set(cache_key, serializer.data, 300)
        return Response(serializer.data)
    
    @action(detail=False, methods=['post'], url_path='add')
    def add_to_cart(self, request):
        product_id = request.data.get('product_id')
        quantity = int(request.data.get('quantity', 1))
        
        try:
            product = Product.objects.get(id=product_id, is_active=True)
        except Product.DoesNotExist:
            return Response({'error': 'Product not found'}, status=404)
        
        if quantity > product.available_stock:
            return Response({'error': f'Only {product.available_stock} available'}, status=400)
        
        cart = self.get_cart(request)
        cart_item, created = CartItem.objects.get_or_create(cart=cart, product=product)
        if not created:
            cart_item.quantity += quantity
            cart_item.save()
        
        cache.delete(f'cart_{request.user.id}')
        serializer = self.get_serializer(cart)
        return Response(serializer.data)
    
    @action(detail=False, methods=['post'], url_path='remove')
    def remove_item(self, request):
        item_id = request.data.get('item_id')
        try:
            cart_item = CartItem.objects.get(id=item_id, cart__user=request.user)
            cart_item.delete()
        except CartItem.DoesNotExist:
            pass
        
        cache.delete(f'cart_{request.user.id}')
        cart = self.get_cart(request)
        serializer = self.get_serializer(cart)
        return Response(serializer.data)
    
    @action(detail=False, methods=['post'], url_path='checkout')
    @transaction.atomic
    def checkout(self, request):
        cart = self.get_cart(request)
        
        if not cart.items.exists():
            return Response({'error': 'Cart is empty'}, status=400)
        
        serializer = CheckoutSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=400)
        
        data = serializer.validated_data
        subtotal = Decimal('0.00')
        
        for cart_item in cart.items.all():
            item_total = Decimal(str(cart_item.quantity)) * cart_item.product.price
            subtotal += item_total


            if cart_item.quantity > cart_item.product.available_stock:
                return Response({
                'error': f'Not enough stock for {cart_item.product.name}',
                'available': cart_item.product.available_stock,
                'requested': cart_item.quantity

                }, status=400)
        
        # Reserve stock
        for cart_item in cart.items.all():
            cart_item.product.reserved_stock += cart_item.quantity
            cart_item.product.save()
        
        tax_rate = Decimal('0.15')
        tax_amount = subtotal * tax_rate
        
          # Shipping: free for orders over 1000 BDT
        shipping_threshold = Decimal('1000.00')
        if subtotal >= shipping_threshold:
            shipping_cost = Decimal('0.00')
        else:
            shipping_cost = Decimal('60.00')
        
        total_amount = subtotal + tax_amount + shipping_cost
        
        # Create order
        try:
            order = Order.objects.create(
                user=request.user,
                subtotal=subtotal,
                tax_amount=tax_amount,
                shipping_cost=shipping_cost,
                discount_amount=Decimal('0.00'),
                total_amount=total_amount,
                shipping_name=data['shipping_name'],
                shipping_phone=data['shipping_phone'],
                shipping_address=data['shipping_address'],
                shipping_city=data['shipping_city'],
                shipping_postal_code=data.get('shipping_postal_code', ''),
                payment_method=data['payment_method'],
                notes=data.get('notes', ''),
                status='pending',
                payment_status='pending'
            )
            
            # Create order items
            for cart_item in cart.items.all():
                OrderItem.objects.create(
                    order=order,
                    product=cart_item.product,
                    product_name=cart_item.product.name,
                    product_sku=cart_item.product.slug,
                    quantity=cart_item.quantity,
                    unit_price=cart_item.product.price,
                    total_price=Decimal(str(cart_item.quantity)) * cart_item.product.price
                )
            
            # Clear cart
            cart.items.all().delete()
            cache.delete(f'cart_{request.user.id}')
            
            # Send confirmation email asynchronously
            send_order_confirmation_email.delay(request.user.email, order.order_number)
            
            return Response({
                'status': 'success',
                'message': 'Order placed successfully!',
                'data': {
                    'order_id': str(order.id),
                    'order_number': order.order_number,
                    'total_amount': str(order.total_amount),
                    'status': order.status
                }
            }, status=status.HTTP_201_CREATED)
            
        except Exception as e:
            logger.error(f"Checkout error: {str(e)}")
            
            # Release reserved stock if order creation fails
            for cart_item in cart.items.all():
                cart_item.product.reserved_stock -= cart_item.quantity
                cart_item.product.save()
            
            return Response({
                'status': 'error',
                'message': 'Failed to create order',
                'detail': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)




class OrderViewSet(viewsets.ReadOnlyModelViewSet):
    
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """Return only current user's orders"""
        return Order.objects.filter(user=self.request.user).prefetch_related('items').order_by('-created_at')
    
    @action(detail=True, methods=['post'], url_path='cancel')
    def cancel_order(self, request, pk=None):
        """Cancel an order"""
        order = self.get_object()
        
        # Check if order can be cancelled
        if order.status not in ['pending', 'processing']:
            return Response({
                'status': 'error',
                'message': f'Order cannot be cancelled. Current status: {order.status}'
            }, status=400)
        
        # Update order status
        order.status = 'cancelled'
        order.save()
        
        # Release reserved stock
        for item in order.items.all():
            if item.product:
                item.product.reserved_stock -= item.quantity
                item.product.save()
        
        return Response({
            'status': 'success',
            'message': 'Order cancelled successfully',
            'data': {
                'order_id': str(order.id),
                'order_number': order.order_number,
                'status': order.status
            }
        })
    
    @action(detail=True, methods=['get'], url_path='track')
    def track_order(self, request, pk=None):
        """Track order status"""
        order = self.get_object()
        
        # Create timeline
        timeline = []
        
        if order.created_at:
            timeline.append({
                'status': 'Order Placed',
                'timestamp': order.created_at,
                'description': 'Your order has been placed'
            })
        
        if order.payment_status == 'paid' and order.paid_at:
            timeline.append({
                'status': 'Payment Confirmed',
                'timestamp': order.paid_at,
                'description': 'Payment has been confirmed'
            })
        
        if order.status == 'processing':
            timeline.append({
                'status': 'Processing',
                'timestamp': order.updated_at,
                'description': 'Your order is being processed'
            })
        
        if order.status == 'shipped' and order.shipped_at:
            timeline.append({
                'status': 'Shipped',
                'timestamp': order.shipped_at,
                'description': 'Your order has been shipped'
            })
        
        if order.status == 'delivered' and order.delivered_at:
            timeline.append({
                'status': 'Delivered',
                'timestamp': order.delivered_at,
                'description': 'Your order has been delivered'
            })
        
        if order.status == 'cancelled':
            timeline.append({
                'status': 'Cancelled',
                'timestamp': order.updated_at,
                'description': 'Your order has been cancelled'
            })
        
        # Calculate estimated delivery date
        estimated_delivery = None
        if order.created_at and order.status not in ['cancelled', 'delivered']:
            estimated_delivery = order.created_at + timedelta(days=5)
        
        return Response({
            'status': 'success',
            'data': {
                'order_number': order.order_number,
                'status': order.status,
                'payment_status': order.payment_status,
                'total_amount': str(order.total_amount),
                'estimated_delivery': estimated_delivery,
                'timeline': timeline
            }
        })