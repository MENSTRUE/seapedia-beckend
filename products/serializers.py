from rest_framework import serializers
from .models import Store, Product

class StoreSerializer(serializers.ModelSerializer):
    seller_username = serializers.CharField(source='seller.username', read_only=True)

    class Meta:
        model = Store
        fields = ('id', 'name', 'description', 'seller_username', 'created_at')
        read_only_fields = ('id', 'seller_username', 'created_at')

class ProductSerializer(serializers.ModelSerializer):
    store_name = serializers.CharField(source='store.name', read_only=True)
    store_id = serializers.IntegerField(source='store.id', read_only=True)

    class Meta:
        model = Product
        fields = ('id', 'name', 'description', 'price', 'stock', 'store_name', 'store_id', 'created_at', 'updated_at')
        read_only_fields = ('id', 'store_name', 'store_id', 'created_at', 'updated_at')
