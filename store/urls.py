from django.urls import path
from . import views

urlpatterns = [
    path('', views.product_list, name='home'),

    # Products
    path('products/', views.product_list, name='product_list'),
    path('products/<int:product_id>/', views.product_detail, name='product_detail'),
    path('products/<int:product_id>/review/',views.add_product_review, name='add_product_review'),

    # Cart
    path('cart/', views.view_cart, name='view_cart'),
    path('cart/add/<int:product_id>/', views.add_to_cart, name='add_to_cart'),
    path('cart/remove/<int:item_id>/', views.remove_from_cart, name='remove_from_cart'),
    path('cart/update/<int:item_id>/', views.update_cart, name='update_cart'),

    # Orders
    path('cart/place-order/', views.place_order, name='place_order'),
    path('orders/', views.order_history, name='order_history'),
    path('orders/<int:order_id>/', views.order_detail, name='order_detail'),

    # Payment and Delivery
    path('orders/<int:order_id>/payment/', views.make_payment, name='make_payment'),
    path('orders/<int:order_id>/delivery/', views.delivery_detail, name='delivery_detail'),

    # Wishlist
    path('wishlist/add/<int:product_id>/',views.add_to_wishlist,name='add_to_wishlist'),
    path('wishlist/',views.view_wishlist,name='view_wishlist'),
    path('wishlist/remove/<int:wishlist_id>/',views.remove_from_wishlist,name='remove_from_wishlist'),

    # Cancel order
    path('order/cancel/<int:order_id>/',views.cancel_order,name='cancel_order'),

    path('admin-dashboard/',views.admin_dashboard,name='admin_dashboard'),
    path('admin-orders/',views.admin_orders,name='admin_orders'),
    path('admin-orders/update/<int:order_id>/',views.update_order_status,name='update_order_status'),
    path('admin-payments/',views.admin_payments, name='admin_payments'),
    path('admin-deliveries/',views.admin_deliveries,name='admin_deliveries'),
    path('admin-deliveries/update/<int:delivery_id>/',views.update_delivery_status,name='update_delivery_status'),
    
]

