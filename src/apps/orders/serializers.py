from django.db import transaction
from rest_framework import serializers
from apps.catalog.models import Product
from apps.orders.models import Order, OrderItem


class OrderItemSerializer(serializers.ModelSerializer):
    product_id = serializers.PrimaryKeyRelatedField(queryset=Product.objects.filter(active=True), source='product')
    product_name = serializers.ReadOnlyField(source='product.name')

    class Meta:
        model = OrderItem
        fields = ['id', 'product_id', 'product_name', 'quantity', 'unit_price']
        read_only_fields = ['id', 'product_name', 'unit_price']

    def validate_quantity(self, value):
        if value < 1:
            raise serializers.ValidationError('Quantity must be at least 1.')
        return value


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True)
    status = serializers.CharField(read_only=True)
    total_amount = serializers.DecimalField(max_digits=14, decimal_places=2, read_only=True)
    reference = serializers.CharField(read_only=True)

    class Meta:
        model = Order
        fields = ['id', 'reference', 'status', 'total_amount', 'items', 'created_at', 'updated_at']
        read_only_fields = ['id', 'reference', 'status', 'total_amount', 'created_at', 'updated_at']

    def create(self, validated_data):
        items_data = validated_data.pop('items')
        user = self.context['request'].user

        with transaction.atomic():
            order = Order.objects.create(user=user, reference=self._generate_reference())
            total_amount = 0
            order_items = []
            for item_data in items_data:
                product = item_data['product']
                unit_price = product.price
                quantity = item_data['quantity']
                order_items.append(OrderItem(order=order, product=product, quantity=quantity, unit_price=unit_price))
                total_amount += unit_price * quantity
            OrderItem.objects.bulk_create(order_items)
            order.total_amount = total_amount
            order.save(update_fields=['total_amount'])
            return order

    def _generate_reference(self):
        import uuid

        return uuid.uuid4().hex[:20].upper()
