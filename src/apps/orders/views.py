from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from apps.orders.models import Order
from apps.orders.serializers import OrderSerializer


class OrderViewSet(viewsets.ModelViewSet):
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.is_staff:
            return Order.objects.select_related('user').prefetch_related('items__product').all()
        return Order.objects.filter(user=user).prefetch_related('items__product')

    def perform_create(self, serializer):
        serializer.save()
