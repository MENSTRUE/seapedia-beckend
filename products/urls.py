from django.urls import path
from . import views

urlpatterns = [
    # Public
    path('', views.PublicProductListView.as_view()),
    path('<int:pk>/', views.PublicProductDetailView.as_view()),
    path('stores/<int:pk>/', views.PublicStoreDetailView.as_view()),
    # Seller
    path('seller/store/', views.SellerStoreView.as_view()),
    path('seller/products/', views.SellerProductListView.as_view()),
    path('seller/products/<int:pk>/', views.SellerProductDetailView.as_view()),
]
