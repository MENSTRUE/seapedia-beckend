from django.urls import path
from . import views

urlpatterns = [
    path('addresses/', views.AddressListCreateView.as_view()),
    path('addresses/<int:pk>/', views.AddressDetailView.as_view()),
    path('cart/', views.CartView.as_view()),
    path('cart/items/', views.CartItemView.as_view()),
    path('cart/items/<int:item_id>/', views.CartItemView.as_view()),
    path('checkout/', views.CheckoutView.as_view()),
    path('checkout/preview/', views.CheckoutPreviewView.as_view()),
    path('buyer/orders/', views.BuyerOrderListView.as_view()),
    path('buyer/orders/<int:pk>/', views.BuyerOrderDetailView.as_view()),
    path('seller/orders/', views.SellerOrderListView.as_view()),
    path('seller/orders/<int:order_id>/process/', views.SellerProcessOrderView.as_view()),
    path('seller/income/', views.SellerIncomeView.as_view()),
    path('admin/vouchers/', views.VoucherListCreateView.as_view()),
    path('admin/promos/', views.PromoListCreateView.as_view()),
    path('vouchers/', views.VoucherPublicListView.as_view()),
    path('promos/', views.PromoPublicListView.as_view()),
]
