from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required,user_passes_test
from django.contrib import messages
from django.db import transaction
from django.db.models import Avg,Count,Sum
from django.core.paginator import Paginator
from accounts.models import Customer
from .forms import ProductReviewForm
from .models import Wishlist
from django.db.models.functions import TruncMonth
from django.core.mail import send_mail
from django.conf import settings
from django.db.models import F
from django.views.decorators.http import require_POST

from .models import (
    Category,
    Cart,
    CartItem,
    Product,
    Order,
    OrderItem,
    Payment,
    Delivery,
    ProductReview,
)


@login_required
def view_cart(request):
    customer, created = Customer.objects.get_or_create(
        user=request.user
    )
    cart, created = Cart.objects.get_or_create(
        customer=customer
    )

    total = sum(item.subtotal for item in cart.items.all())

    return render(
        request,
        'store/cart.html',
        {'cart': cart, 'total': total}
    )


@login_required
def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    print("PRODUCT:", product.name)
    print("STOCK:", product.stock)

    if not product.is_active:
        messages.error(request, "This product is unavailable!")
        return redirect('product_list')

    if product.stock <= 0:
        messages.error(request, "This product is out of stock!")
        return redirect('product_list')

    customer, created = Customer.objects.get_or_create(
        user=request.user
    )
    cart, created = Cart.objects.get_or_create(
        customer=customer
    )

    item, created = CartItem.objects.get_or_create(
        cart=cart,
        product=product
    )

    if not created:
        if item.quantity >= product.stock:
            messages.error(request, "Available stock limit reached!")
            return redirect('view_cart')

        item.quantity += 1
        item.save()

    messages.success(request, "Product added to cart!")
    return redirect('view_cart')


@login_required
def remove_from_cart(request, item_id):
    customer = get_object_or_404(
        Customer,
        user=request.user
    )
    cart = get_object_or_404(Cart, customer=customer)

    item = get_object_or_404(
        CartItem,
        id=item_id,
        cart=cart
    )

    item.delete()

    messages.success(request, "Product removed from cart!")
    return redirect('view_cart')


@login_required
def update_cart(request, item_id):
    customer = get_object_or_404(
        Customer,
        user=request.user
    )
    cart = get_object_or_404(Cart, customer=customer)

    item = get_object_or_404(
        CartItem,
        id=item_id,
        cart=cart
    )

    try:
        quantity = int(request.POST.get('quantity', 1))
    except (ValueError, TypeError):
        messages.error(request, "Enter a valid quantity!")
        return redirect('view_cart')

    if quantity <= 0:
        item.delete()
        messages.success(request, "Product removed from cart!")

    elif quantity > item.product.stock:
        messages.error(
            request,
            f"Only {item.product.stock} items are available!"
        )

    else:
        item.quantity = quantity
        item.save()
        messages.success(request, "Cart updated!")

    return redirect('view_cart')


def product_list(request):
    query = request.GET.get('q', '')
    category_id = request.GET.get('category', '')
    sort_by = request.GET.get('sort', 'newest')

    products = Product.objects.filter(is_active=True)
    categories = Category.objects.all()

    if query:
        products = products.filter(name__icontains=query)

    if category_id:
        products = products.filter(category_id=category_id)

    products = products.annotate(
        average_rating=Avg('reviews__rating'),
        review_count=Count('reviews')
    )

    # Product sorting
    if sort_by == 'price_low':
        products = products.order_by('price')
    elif sort_by == 'price_high':
        products = products.order_by('-price')
    elif sort_by == 'name':
        products = products.order_by('name')
    else:
        products = products.order_by('-created_at')

    paginator = Paginator(products, 6)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(
        request,
        'store/products.html',
        {
            'products': page_obj,
            'page_obj': page_obj,
            'query': query,
            'categories': categories,
            'selected_category': category_id,
            'sort_by': sort_by,
        }
    )

def product_detail(request, product_id):
    product = get_object_or_404(
        Product,
        id=product_id,
        is_active=True
    )

    reviews = product.reviews.all()

    average_rating = reviews.aggregate(
        average=Avg('rating')
    )['average']

    review_count = reviews.count()

    return render(request, 'store/product_detail.html', {
        'product': product,
        'reviews': reviews,
        'average_rating': average_rating,
        'review_count': review_count
    })


@login_required
@transaction.atomic
def place_order(request):
    if request.method != 'POST':
        return redirect('view_cart')

    customer = get_object_or_404(
        Customer,
        user=request.user
    )

    cart = get_object_or_404(
        Cart,
        customer=customer
    )

    cart_items = list(
        cart.items.select_related('product')
    )

    if not cart_items:
        messages.error(request, "Your cart is empty!")
        return redirect('view_cart')

    shipping_address = request.POST.get(
        'shipping_address', ''
    ).strip()

    if not shipping_address:
        messages.error(
            request,
            "Shipping address is required!"
        )
        return redirect('view_cart')

    # Lock products while checking and updating stock
    product_ids = [item.product_id for item in cart_items]

    locked_products = Product.objects.select_for_update().filter(
        id__in=product_ids
    ).order_by('id')

    products = {
        product.id: product
        for product in locked_products
    }

    # Validate stock before creating the order
    for item in cart_items:
        product = products.get(item.product_id)

        if product is None or not product.is_active:
            messages.error(
                request,
                "One or more products are unavailable!"
            )
            return redirect('view_cart')

        if item.quantity > product.stock:
            messages.error(
                request,
                f"Only {product.stock} units of "
                f"{product.name} are available!"
            )
            return redirect('view_cart')

    # Calculate total using the locked product prices
    total = sum(
        products[item.product_id].price * item.quantity
        for item in cart_items
    )

    # Create order
    order = Order.objects.create(
        customer=customer,
        total_amount=total,
        shipping_address=shipping_address
    )

    # Create order items and reduce stock
    for item in cart_items:
        product = products[item.product_id]

        OrderItem.objects.create(
            order=order,
            product=product,
            product_name=product.name,
            unit_price=product.price,
            quantity=item.quantity
        )

        product.stock -= item.quantity

        product.save(update_fields=['stock'])

    # Automatically create delivery record
    Delivery.objects.create(
        order=order,
        address=shipping_address
    )

    # Clear cart
    cart.items.all().delete()
    transaction.on_commit(
    lambda: send_order_confirmation_email(order)
)

    messages.success(
        request,
        "Order placed successfully!"
    )

    return redirect('view_cart')


@login_required
def order_history(request):
    customer = get_object_or_404(
        Customer,
        user=request.user
    )

    orders = Order.objects.filter(
        customer=customer
    ).prefetch_related('items')

    return render(
        request,
        'store/order_history.html',
        {'orders': orders}
    )


@login_required
def order_detail(request, order_id):
    customer = get_object_or_404(
        Customer,
        user=request.user
    )

    order = get_object_or_404(
        Order,
        id=order_id,
        customer=customer
    )

    return render(
        request,
        'store/order_detail.html',
        {'order': order}
    )

@login_required
@require_POST
def cancel_order(request, order_id):
    with transaction.atomic():

        customer = get_object_or_404(
            Customer,
            user=request.user
        )

        order = get_object_or_404(
            Order.objects.select_for_update(),
            id=order_id,
            customer=customer
        )

        if order.status == 'pending':

            order_items = OrderItem.objects.filter(order=order)

            for item in order_items:
                Product.objects.filter(
                    id=item.product_id
                ).update(
                    stock=F('stock') + item.quantity
                )

            order.status = 'cancelled'
            order.save(update_fields=['status'])

            messages.success(
                request,
                'Your order has been cancelled successfully.'
            )

        else:
            messages.error(
                request,
                'Only pending orders can be cancelled.'
            )

    return redirect('order_detail', order_id=order.id)

@login_required
def make_payment(request, order_id):
    if request.method == 'POST':
        customer = get_object_or_404(
            Customer,
            user=request.user
        )

        order = get_object_or_404(
            Order,
            id=order_id,
            customer=customer
        )

        method = request.POST.get('method')

        if method not in Payment.Method.values:
            messages.error(request, "Invalid payment method.")
            return redirect(
                'order_detail',
                order_id=order.id
            )

        payment, created = Payment.objects.get_or_create(
            order=order,
            defaults={
                'method': method,
                'amount': order.total_amount,
                'status': Payment.Status.PENDING
            }
        )

        if not created:
            messages.error(
                request,
                "Payment record already exists."
            )
            return redirect(
                'order_detail',
                order_id=order.id
            )

        if method == Payment.Method.COD:
            messages.success(
                request,
                "Cash on Delivery selected!"
            )
        else:
            messages.success(
                request,
                "Payment record created. "
                "Online payment is not yet processed."
            )

        return redirect(
            'order_detail',
            order_id=order.id
        )

    return redirect(
        'order_detail',
        order_id=order_id
    )


@login_required
def delivery_detail(request, order_id):
    customer = get_object_or_404(
        Customer,
        user=request.user
    )

    order = get_object_or_404(
        Order,
        id=order_id,
        customer=customer
    )

    delivery = get_object_or_404(
        Delivery,
        order=order
    )

    return render(
        request,
        'store/delivery_detail.html',
        {
            'delivery': delivery,
            'order': order
        }
    )

@login_required
def add_product_review(request, product_id):
    product = get_object_or_404(
        Product,
        id=product_id,
        is_active=True
    )

    customer = get_object_or_404(
        Customer,
        user=request.user
    )

    # Check whether customer ordered this product
    has_purchased = OrderItem.objects.filter(
        order__customer=customer,
        product=product
    ).exclude(
        order__status='delivered'
    ).exists()

    if not has_purchased:
        messages.error(
            request,
            "You must order this product before reviewing it!"
        )
        return redirect('product_detail', product_id=product.id)

    # Prevent duplicate reviews
    if ProductReview.objects.filter(
        product=product,
        customer=customer
    ).exists():
        messages.error(
            request,
            "You have already reviewed this product!"
        )
        return redirect('product_detail', product_id=product.id)

    if request.method == 'POST':
        form = ProductReviewForm(request.POST)

        if form.is_valid():
            review = form.save(commit=False)
            review.product = product
            review.customer = customer
            review.save()

            messages.success(
                request,
                "Review submitted successfully!"
            )
            return redirect('product_detail', product_id=product.id)

    else:
        form = ProductReviewForm()

    return render(request, 'store/add_review.html', {
        'form': form,
        'product': product
    })

@login_required
def add_to_wishlist(request, product_id):

    customer = get_object_or_404(
        Customer,
        user=request.user
    )

    product = get_object_or_404(
        Product,
        id=product_id,
        is_active=True
    )

    wishlist_item, created = Wishlist.objects.get_or_create(
        customer=customer,
        product=product
    )

    if created:
        messages.success(
            request,
            "Product added to your wishlist!"
        )
    else:
        messages.info(
            request,
            "This product is already in your wishlist!"
        )

    return redirect('product_list')

@login_required
def view_wishlist(request):

    customer = get_object_or_404(
        Customer,
        user=request.user
    )

    wishlist_items = Wishlist.objects.filter(
        customer=customer
    ).select_related('product')

    return render(
        request,
        'store/wishlist.html',
        {
            'wishlist_items': wishlist_items
        }
    )

@login_required
def remove_from_wishlist(request, wishlist_id):

    customer = get_object_or_404(
        Customer,
        user=request.user
    )

    wishlist_item = get_object_or_404(
        Wishlist,
        id=wishlist_id,
        customer=customer
    )

    wishlist_item.delete()

    messages.success(
        request,
        "Product removed from your wishlist!"
    )

    return redirect('view_wishlist')
@user_passes_test(lambda user: user.is_authenticated and user.is_staff)
def admin_orders(request):
    orders = Order.objects.select_related(
        'customer__user'
    ).order_by('-created_at')

    return render(
        request,
        'store/admin_orders.html',
        {'orders': orders}
    )


@user_passes_test(lambda user: user.is_authenticated and user.is_staff)
def update_order_status(request, order_id):

    if request.method != 'POST':
        return redirect('admin_orders')

    with transaction.atomic():

        order = get_object_or_404(
            Order.objects.select_for_update(),
            id=order_id
        )

        old_status = order.status
        new_status = request.POST.get('status')

        allowed_statuses = [
            'pending', 'paid', 'shipped',
            'delivered', 'cancelled'
        ]

        if new_status not in allowed_statuses:
            messages.error(request, 'Invalid order status.')

        elif old_status == 'cancelled' and new_status != 'cancelled':
            messages.error(
                request,
                'Cancelled orders cannot be reopened.'
            )

        elif new_status == 'paid':

            payment = Payment.objects.filter(order=order).first()

            if not payment or payment.status != 'completed':
                messages.error(
                    request,
                    'Payment must be completed before marking this order as paid.'
                )
            else:
                order.status = 'paid'
                order.save()
                messages.success(request, 'Order marked as paid.')

        elif new_status == 'cancelled':

            if old_status != 'pending':
                messages.error(
                    request,
                    'Only pending orders can be cancelled.'
                )
            else:
                for item in OrderItem.objects.filter(order=order):
                    product = Product.objects.select_for_update().get(
                        pk=item.product_id
                    )
                    product.stock += item.quantity
                    product.save(update_fields=['stock'])

                order.status = 'cancelled'
                order.save()

                messages.success(
                    request,
                    'Order cancelled and stock restored.'
                )

        else:
            order.status = new_status
            order.save()

            messages.success(
                request,
                'Order status updated.'
            )

        if order.status != old_status:
            transaction.on_commit(
                lambda: send_order_status_email(order)
            )

    return redirect('admin_orders')


@user_passes_test(lambda user: user.is_authenticated and user.is_staff)
def admin_payments(request):

    payments = Payment.objects.select_related(
        'order_customer_user'
    ).order_by('-id')

    return render(
        request,
        'store/admin_payments.html',
        {'payments': payments}
    )


@user_passes_test(lambda user: user.is_authenticated and user.is_staff)
def admin_deliveries(request):

    deliveries = Delivery.objects.select_related(
        'order_customer_user'
    ).order_by('-id')

    return render(
        request,
        'store/admin_deliveries.html',
        {'deliveries': deliveries}
    )


@user_passes_test(lambda user: user.is_authenticated and user.is_staff)
def update_delivery_status(request, delivery_id):

    if request.method == 'POST':

        delivery = get_object_or_404(
            Delivery,
            id=delivery_id
        )

        new_status = request.POST.get('status')

        allowed_statuses = [
            'preparing',
            'in_transit',
            'delivered',
            'returned'
        ]

        if new_status in allowed_statuses:

            delivery.status = new_status
            delivery.save()

            messages.success(
                request,
                'Delivery status updated successfully!'
            )

        else:
            messages.error(
                request,
                'Invalid delivery status.'
            )

    return redirect('admin_deliveries')


# Order confirmation email
def send_order_confirmation_email(order):

    customer_email = order.customer.user.email

    if not customer_email:
        return

    subject = f"Order Confirmation - Order #{order.id}"

    message = f"""
Hello {order.customer.user.username},

Your order has been placed successfully.

Order ID: {order.id}
Total Amount: Rs. {order.total_amount}

Thank you for shopping with us!
"""

    send_mail(
        subject,
        message,
        settings.DEFAULT_FROM_EMAIL,
        [customer_email],
        fail_silently=False,
    )


# Order status update email
def send_order_status_email(order):

    customer_email = order.customer.user.email

    if not customer_email:
        return

    subject = f"Order #{order.id} Status Updated"

    message = f"""
Hello {order.customer.user.username},

Your order status has been updated.

Order ID: {order.id}
New Status: {order.status}

Thank you for shopping with us!
"""

    send_mail(
        subject,
        message,
        settings.DEFAULT_FROM_EMAIL,
        [customer_email],
        fail_silently=False,
    )
@user_passes_test(lambda user: user.is_authenticated and user.is_staff)
    
def admin_dashboard(request):

    total_customers = Customer.objects.count()
    total_products = Product.objects.count()
    total_orders = Order.objects.count()

    total_sales = Payment.objects.filter(
        status='completed'
    ).aggregate(total=Sum('amount'))['total'] or 0

    pending_orders = Order.objects.filter(
        status='pending'
    ).count()

    low_stock_products = Product.objects.filter(
        is_active=True,
        stock__lte=5
    ).order_by('stock')

    recent_orders = Order.objects.select_related(
        'customer__user'
    ).order_by('-created_at')[:5]

    monthly_sales = Payment.objects.filter(
        status='completed',
        paid_at__isnull=False
    ).annotate(
        month=TruncMonth('paid_at')
    ).values(
        'month'
    ).annotate(
        total=Sum('amount')
    ).order_by('month')

    best_selling_products = OrderItem.objects.filter(
        order__status__in=['paid', 'shipped', 'delivered']
    ).values(
        'product_name'
    ).annotate(
        total_sold=Sum('quantity')
    ).order_by('-total_sold')[:5]

    order_status_report = Order.objects.values(
        'status'
    ).annotate(
        total=Count('id')
    ).order_by('status')

    context = {
        'total_customers': total_customers,
        'total_products': total_products,
        'total_orders': total_orders,
        'total_sales': total_sales,
        'pending_orders': pending_orders,
        'low_stock_products': low_stock_products,
        'recent_orders': recent_orders,
        'monthly_sales': monthly_sales,
        'best_selling_products': best_selling_products,
        'order_status_report': order_status_report,
    }

    return render(request, 'store/admin_dashboard.html', context)