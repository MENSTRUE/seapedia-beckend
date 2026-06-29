from rest_framework import serializers
from .models import DeliveryJob

class DeliveryJobSerializer(serializers.ModelSerializer):
    order_id = serializers.IntegerField(source='order.id', read_only=True)
    store_name = serializers.CharField(source='order.store.name', read_only=True)
    delivery_method = serializers.CharField(source='order.delivery_method', read_only=True)
    delivery_address = serializers.SerializerMethodField()

    class Meta:
        model = DeliveryJob
        fields = ('id', 'order_id', 'store_name', 'delivery_method',
                  'delivery_address', 'status', 'earning', 'taken_at', 'completed_at', 'created_at')

    def get_delivery_address(self, obj):
        if obj.order.address:
            a = obj.order.address
            return f"{a.street}, {a.city}, {a.province}"
        return None
