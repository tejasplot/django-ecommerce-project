from django.contrib import admin
from .models import (
    Category, Product, Cart, CartItem,
    Order, OrderItem, Payment, Delivery
)
from .models import ProductReview
from .models import Wishlist
@admin.register(ProductReview)
class ProductReviewAdmin(admin.ModelAdmin):
    list_display = ('product', 'customer', 'rating', 'created_at')
    list_filter = ('rating', 'created_at')
    search_fields = (
        'product__name',
        'customer_user_username',
        'comment'
    )


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'customer', 'status', 'total_amount', 'created_at')
    list_filter = ('status',)
    inlines = [OrderItemInline]


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'price', 'stock', 'is_active')
    list_filter = ('category', 'is_active')
    search_fields = ('name',)


admin.site.register([
    Category, Cart, CartItem, Payment, Delivery
])

@admin.register(Wishlist)
class WishlistAdmin(admin.ModelAdmin):
    list_display = ('customer', 'product', 'created_at')
    search_fields = (
        'customer_user_username',
        'product__name'
    )
    list_filter = ('created_at',)
