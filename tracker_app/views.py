from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import ShiftRecord
from core_logic.models_oop import DeliveryShift
from core_logic.analytics import (
    validate_and_create_shift,
    filter_high_profit_shifts,
    get_unique_zones,
    get_platform_summary,
)


def signup_view(request):
    """Handles new delivery partner registration."""
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f"Welcome to SpideyShift, {user.username}! Your account is ready.")
            return redirect('dashboard')
        else:
            for error in form.errors.values():
                messages.error(request, error)
    else:
        form = UserCreationForm()
    return render(request, 'tracker_app/signup.html', {'form': form})


def login_view(request):
    """Handles delivery partner login."""
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, f"Logged in as {username}!")
                return redirect('dashboard')
        messages.error(request, "Invalid username or password.")
    else:
        form = AuthenticationForm()
    return render(request, 'tracker_app/login.html', {'form': form})


def logout_view(request):
    """Logs out user safely."""
    logout(request)
    messages.info(request, "Logged out successfully.")
    return redirect('login')


@login_required(login_url='login')
def dashboard_view(request):
    """Handles shift form submission and displays user-specific shift logs."""
    if request.method == 'POST':
        platform = request.POST.get('platform', '')
        zone = request.POST.get('zone', '')
        orders_count = request.POST.get('orders_count', 0)
        base_pay = request.POST.get('base_pay', 0)
        tips = request.POST.get('tips', 0)
        ev_rent = request.POST.get('ev_rent', 0)
        battery_swap = request.POST.get('battery_swap', 0)
        shift_date = request.POST.get('shift_date') or None

        try:
            ev_shift = validate_and_create_shift(
                platform=platform,
                zone=zone,
                orders_count=orders_count,
                base_pay=base_pay,
                tips=tips,
                ev_rent=ev_rent,
                battery_swap=battery_swap,
            )

            record_data = {
                'user': request.user,
                'platform': ev_shift.platform,
                'zone': ev_shift.zone,
                'orders_count': ev_shift.orders_count,
                'base_pay': ev_shift.base_pay,
                'tips': ev_shift.tips,
                'ev_rent': ev_shift.ev_rent,
                'battery_swap': ev_shift.battery_swap,
                'bonus': ev_shift.calculate_target_bonus(),
                'net_profit': ev_shift.calculate_net_profit(),
            }
            if shift_date:
                record_data['shift_date'] = shift_date

            ShiftRecord.objects.create(**record_data)
            messages.success(request, f"Shift logged! Net Profit: ₹{ev_shift.calculate_net_profit()}")
            return redirect('dashboard')

        except ValueError as err:
            messages.error(request, str(err))

    selected_platform = request.GET.get('platform', '').strip()
    
    # Filter only the logged-in user's shifts!
    user_shifts = ShiftRecord.objects.filter(user=request.user)
    shifts = user_shifts.filter(platform=selected_platform) if selected_platform else user_shifts

    high_profit_shifts = filter_high_profit_shifts(shifts, min_profit=500.0)
    unique_zones = get_unique_zones(user_shifts)
    platform_summary = get_platform_summary(user_shifts)

    total_net_profit = round(sum(float(s.net_profit) for s in shifts), 2)
    total_orders = sum(int(s.orders_count) for s in shifts)
    total_bonus = round(sum(float(s.bonus) for s in shifts), 2)

    context = {
        'shifts': shifts,
        'selected_platform': selected_platform,
        'high_profit_count': len(high_profit_shifts),
        'unique_zones': unique_zones,
        'platform_summary': platform_summary,
        'total_net_profit': total_net_profit,
        'total_orders': total_orders,
        'total_bonus': total_bonus,
        'platforms': sorted(DeliveryShift.SUPPORTED_PLATFORMS),
    }
    return render(request, 'tracker_app/dashboard.html', context)


@login_required(login_url='login')
def edit_shift_view(request, shift_id):
    """Updates an existing shift record safely."""
    shift = get_object_or_404(ShiftRecord, id=shift_id, user=request.user)

    if request.method == 'POST':
        try:
            ev_shift = validate_and_create_shift(
                platform=request.POST.get('platform', ''),
                zone=request.POST.get('zone', ''),
                orders_count=request.POST.get('orders_count', 0),
                base_pay=request.POST.get('base_pay', 0),
                tips=request.POST.get('tips', 0),
                ev_rent=request.POST.get('ev_rent', 0),
                battery_swap=request.POST.get('battery_swap', 0),
            )

            shift.platform = ev_shift.platform
            shift.zone = ev_shift.zone
            shift.orders_count = ev_shift.orders_count
            shift.base_pay = ev_shift.base_pay
            shift.tips = ev_shift.tips
            shift.ev_rent = ev_shift.ev_rent
            shift.battery_swap = ev_shift.battery_swap
            shift.bonus = ev_shift.calculate_target_bonus()
            shift.net_profit = ev_shift.calculate_net_profit()

            if request.POST.get('shift_date'):
                shift.shift_date = request.POST.get('shift_date')

            shift.save()
            messages.success(request, f"Shift updated! New Net Profit: ₹{shift.net_profit}")
            return redirect('dashboard')
        except ValueError as err:
            messages.error(request, str(err))

    context = {
        'shift': shift,
        'platforms': sorted(DeliveryShift.SUPPORTED_PLATFORMS),
    }
    return render(request, 'tracker_app/edit_shift.html', context)


@login_required(login_url='login')
def delete_shift_view(request, shift_id):
    """Deletes a specific shift record safely."""
    if request.method == 'POST':
        shift = get_object_or_404(ShiftRecord, id=shift_id, user=request.user)
        shift.delete()
        messages.success(request, "Shift record deleted.")
    return redirect('dashboard')