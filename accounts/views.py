from django.contrib import messages
from django.contrib.auth import login
from django.shortcuts import render, redirect
from .forms import CustomerRegistrationForm
from .models import Customer
from django.contrib.auth.decorators import login_required
from .forms import CustomerProfileForm
from store.models import Order

@login_required
def customer_dashboard(request):

    customer = Customer.objects.get(user=request.user)

    orders = Order.objects.filter(
        customer=customer
    ).order_by('-created_at')

    total_orders = orders.count()

    pending_orders = orders.filter(
        status='pending'
    ).count()

    delivered_orders = orders.filter(
        status='delivered'
    ).count()

    cancelled_orders = orders.filter(
        status='cancelled'
    ).count()

    recent_orders = orders[:5]

    context = {
        'customer': customer,
        'total_orders': total_orders,
        'pending_orders': pending_orders,
        'delivered_orders': delivered_orders,
        'cancelled_orders': cancelled_orders,
        'recent_orders': recent_orders,
    }

    return render(
        request,
        'accounts/dashboard.html',
        context
    )

def register(request):
    if request.user.is_authenticated:
        return redirect('view_cart')

    if request.method == 'POST':
        form = CustomerRegistrationForm(request.POST)

        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Account created successfully!')
            return redirect('view_cart')

    else:
        form = CustomerRegistrationForm()

    return render(request, 'accounts/register.html', {'form': form})

@login_required
def customer_profile(request):

    customer = Customer.objects.get(user=request.user)

    if request.method == 'POST':
        form = CustomerProfileForm(
            request.POST,
            instance=customer
        )

        if form.is_valid():
            form.save()

            messages.success(
                request,
                'Profile updated successfully!'
            )

            return redirect('customer_profile')

    else:
        form = CustomerProfileForm(instance=customer)

    return render(
        request,
        'accounts/profile.html',
        {'form': form}
    )
