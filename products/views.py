from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from django.shortcuts import get_object_or_404
from .models import Store, Product
from .serializers import StoreSerializer, ProductSerializer
from users.permissions import IsSeller

# --- PUBLIC ---
class PublicProductListView(generics.ListAPIView):
    permission_classes = [AllowAny]
    serializer_class = ProductSerializer
    queryset = Product.objects.select_related('store').all()

    def get_queryset(self):
        qs = super().get_queryset()
        search = self.request.query_params.get('search')
        store_id = self.request.query_params.get('store_id')
        if search:
            qs = qs.filter(name__icontains=search)
        if store_id:
            qs = qs.filter(store_id=store_id)
        return qs

class PublicProductDetailView(generics.RetrieveAPIView):
    permission_classes = [AllowAny]
    serializer_class = ProductSerializer
    queryset = Product.objects.all()

class PublicStoreDetailView(generics.RetrieveAPIView):
    permission_classes = [AllowAny]
    serializer_class = StoreSerializer
    queryset = Store.objects.all()

# --- SELLER ---
class SellerStoreView(APIView):
    permission_classes = [IsSeller]

    def get(self, request):
        try:
            store = request.user.store
            return Response(StoreSerializer(store).data)
        except Store.DoesNotExist:
            return Response({'detail': 'No store yet'}, status=404)

    def post(self, request):
        if hasattr(request.user, 'store'):
            return Response({'error': 'Store already exists'}, status=400)
        serializer = StoreSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(seller=request.user)
        return Response(serializer.data, status=201)

    def put(self, request):
        store = get_object_or_404(Store, seller=request.user)
        serializer = StoreSerializer(store, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

class SellerProductListView(generics.ListCreateAPIView):
    permission_classes = [IsSeller]
    serializer_class = ProductSerializer

    def get_queryset(self):
        return Product.objects.filter(store__seller=self.request.user)

    def perform_create(self, serializer):
        store = get_object_or_404(Store, seller=self.request.user)
        serializer.save(store=store)

class SellerProductDetailView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [IsSeller]
    serializer_class = ProductSerializer

    def get_queryset(self):
        return Product.objects.filter(store__seller=self.request.user)
