from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.mail import send_mail
from django.conf import settings
from django.contrib.auth.models import User
from django.db.models import Sum, Count, Q
from django.http import JsonResponse
from django.db import transaction
from decimal import Decimal
from datetime import datetime

import time
from django.http import HttpResponse
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.units import inch
import io
from accounts.models import UserProfile, FarmerProfile, CustomerProfile
from .models import Product, Order, Cart
from .forms import ProductForm, OrderStatusForm

# Admin Dashboard
@login_required
def admin_dashboard(request):
    try:
        user_profile = UserProfile.objects.get(user=request.user)
        if user_profile.role != 'admin' and not request.user.is_superuser:
            messages.error(request, 'Access denied. Admin privileges required.')
            return redirect('dashboard')
    except UserProfile.DoesNotExist:
        if not request.user.is_superuser:
            messages.error(request, 'Access denied. Admin privileges required.')
            return redirect('dashboard')
    
    pending_farmers = UserProfile.objects.filter(role='farmer', is_approved=False)
    total_products = Product.objects.count()
    total_orders = Order.objects.count()
    total_farmers = UserProfile.objects.filter(role='farmer', is_approved=True).count()
    total_customers = UserProfile.objects.filter(role='customer').count()
    
    context = {
        'pending_farmers': pending_farmers,
        'total_products': total_products,
        'total_orders': total_orders,
        'total_farmers': total_farmers,
        'total_customers': total_customers,
    }
    return render(request, 'marketplace/admin_dashboard.html', context)
# Farmer Views
@login_required
def farmer_dashboard(request):
    user_profile = get_object_or_404(UserProfile, user=request.user)
    if user_profile.role != 'farmer' or not user_profile.is_approved:
        messages.error(request, 'Access denied or account not approved')
        return redirect('dashboard')
    
    products = Product.objects.filter(farmer=request.user)
    # Order by timestamp descending (most recent first)
    orders = Order.objects.filter(product__farmer=request.user).order_by('-ordered_at')
    
    total_products = products.count()
    total_orders = orders.count()
    pending_orders = orders.filter(status='pending').count()
    available_products = products.filter(is_available=True).count()
    total_sales = orders.aggregate(total=Sum('total_price'))['total'] or 0
    delivered_orders = orders.filter(status='delivered').count()
    
    context = {
        'products': products,
        'orders': orders,
        'total_products': total_products,
        'total_orders': total_orders,
        'pending_orders': pending_orders,
        'available_products': available_products,
        'total_sales': total_sales,
        'delivered_orders': delivered_orders,
    }
    return render(request, 'marketplace/farmer_dashboard.html', context)
# Customer Views
@login_required
def customer_dashboard(request):
    user_profile = get_object_or_404(UserProfile, user=request.user)
    if user_profile.role != 'customer':
        messages.error(request, 'Access denied')
        return redirect('dashboard')
    
    products = Product.objects.filter(is_available=True)
    orders = Order.objects.filter(customer=request.user)
    
    total_products = products.count()
    total_orders = orders.count()
    pending_orders = orders.filter(status='pending').count()
    cart_count = Cart.objects.filter(customer=request.user).count()
    categories = Product.objects.filter(is_available=True).values_list('unit', flat=True).distinct()
    
    context = {
        'products': products,
        'orders': orders,
        'total_products': total_products,
        'total_orders': total_orders,
        'pending_orders': pending_orders,
        'cart_count': cart_count,
        'categories': categories,
    }
    return render(request, 'marketplace/customer_dashboard.html', context)

@login_required
def view_cart(request):
    user_profile = get_object_or_404(UserProfile, user=request.user)
    if user_profile.role != 'customer':
        messages.error(request, 'Access denied')
        return redirect('dashboard')
    
    cart_items = Cart.objects.filter(customer=request.user)
    
    # Calculate totals safely using Decimal
    total = Decimal('0')
    for item in cart_items:
        item.total_price = item.product.price * item.quantity
        total += item.total_price
    
    # Calculate tax and grand total
    tax_rate = Decimal('0.05')  # 5% tax
    tax_amount = total * tax_rate
    grand_total = total + tax_amount
    
    context = {
        'cart_items': cart_items,
        'total': total,
        'tax_amount': tax_amount,
        'grand_total': grand_total,
    }
    return render(request, 'marketplace/cart.html', context)

@login_required
def payment_page(request):
    user_profile = get_object_or_404(UserProfile, user=request.user)
    if user_profile.role != 'customer':
        messages.error(request, 'Access denied')
        return redirect('dashboard')
    
    cart_items = Cart.objects.filter(customer=request.user)
    
    # Calculate totals safely using Decimal
    subtotal = Decimal('0')
    for item in cart_items:
        subtotal += item.product.price * item.quantity
    
    # Calculate tax and grand total
    tax_rate = Decimal('0.05')  # 5% tax
    tax_amount = subtotal * tax_rate
    grand_total = subtotal + tax_amount
    
    context = {
        'cart_items_count': cart_items.count(),
        'subtotal': subtotal,
        'tax_amount': tax_amount,
        'grand_total': grand_total,
    }
    return render(request, 'marketplace/payment.html', context)

# @login_required
# def process_payment(request):
#     if request.method == 'POST':
#         payment_method = request.POST.get('payment_method')
        
#         user_profile = get_object_or_404(UserProfile, user=request.user)
#         cart_items = Cart.objects.filter(customer=request.user)
        
#         if not cart_items:
#             return JsonResponse({'success': False, 'message': 'Cart is empty'})
        
#         try:
#             # Use transaction to ensure data consistency
#             with transaction.atomic():
#                 # Check stock availability
#                 for cart_item in cart_items:
#                     if cart_item.quantity > cart_item.product.quantity:
#                         return JsonResponse({
#                             'success': False, 
#                             'message': f'Not enough quantity for {cart_item.product.name}. Available: {cart_item.product.quantity}'
#                         })
                
#                 orders_created = []
                
#                 # Create orders and update stock
#                 for cart_item in cart_items:
#                     # Get customer profile
#                     try:
#                         customer_profile = CustomerProfile.objects.get(user=request.user)
#                         shipping_address = customer_profile.shipping_address
#                     except CustomerProfile.DoesNotExist:
#                         shipping_address = "Default Address"
                    
#                     # Calculate total price using Decimal
#                     total_price = Decimal(str(cart_item.product.price)) * Decimal(str(cart_item.quantity))
                    
#                     # Create order
#                     order = Order.objects.create(
#                         customer=request.user,
#                         product=cart_item.product,
#                         quantity=cart_item.quantity,
#                         total_price=total_price,
#                         shipping_address=shipping_address,
#                         payment_method=payment_method,
#                         status='confirmed'
#                     )
#                     orders_created.append(order)
                    
#                     # Update product quantity
#                     product = cart_item.product
#                     product.quantity -= cart_item.quantity
#                     if product.quantity <= 0:
#                         product.is_available = False
#                         product.quantity = 0
#                     product.save()
                
#                 # Send emails after all orders are created
#                 send_order_emails(orders_created, payment_method)
                
#                 # Clear cart after successful order creation
#                 cart_items.delete()
                
#                 return JsonResponse({
#                     'success': True, 
#                     'message': 'Payment successful! Order placed.',
#                     'order_count': len(orders_created),
#                     'redirect_url': '/marketplace/customer/dashboard/'
#                 })
                
#         except Exception as e:
#             return JsonResponse({
#                 'success': False, 
#                 'message': f'Error processing payment: {str(e)}'
#             })
    
#     return JsonResponse({'success': False, 'message': 'Invalid request'})
@login_required
def process_payment(request):
    if request.method == 'POST':
        payment_method = request.POST.get('payment_method')
        
        cart_items = Cart.objects.filter(customer=request.user)
        
        if not cart_items:
            return JsonResponse({'success': False, 'message': 'Cart is empty'})
        
        try:
            with transaction.atomic():
                # Check stock availability
                for cart_item in cart_items:
                    if cart_item.quantity > cart_item.product.quantity:
                        return JsonResponse({
                            'success': False, 
                            'message': f'Not enough quantity for {cart_item.product.name}'
                        })
                
                orders_created = []
                
                # Use a default shipping address
                shipping_address = f"{request.user.get_full_name() or request.user.username}, Address not specified"
                
                # Create orders and update stock
                for cart_item in cart_items:
                    total_price = Decimal(str(cart_item.product.price)) * Decimal(str(cart_item.quantity))
                    
                    order = Order.objects.create(
                        customer=request.user,
                        product=cart_item.product,
                        quantity=cart_item.quantity,
                        total_price=total_price,
                        shipping_address=shipping_address,
                        payment_method=payment_method,
                        status='confirmed'
                    )
                    orders_created.append(order)
                    
                    # Update product quantity
                    product = cart_item.product
                    product.quantity -= cart_item.quantity
                    if product.quantity <= 0:
                        product.is_available = False
                    product.save()
                
                # Send emails
                send_order_emails(orders_created, payment_method)
                
                # Clear cart
                cart_items.delete()
                
                return JsonResponse({
                    'success': True, 
                    'message': 'Payment successful! Order placed.',
                    'order_count': len(orders_created),
                    'redirect_url': '/marketplace/customer/dashboard/'
                })
                
        except Exception as e:
            return JsonResponse({
                'success': False, 
                'message': f'Error processing payment: {str(e)}'
            })
    
    return JsonResponse({'success': False, 'message': 'Invalid request'})
def send_order_emails(orders, payment_method):
    """Send emails for all orders"""
    for order in orders:
        try:
            # Email to farmer
            farmer_subject = f'🚜 New Order Received - Order #{order.id}'
            farmer_message = f'''
Hello {order.product.farmer.username},

Great news! You have received a new order on GreenCart.

Order Details:
- Order ID: #{order.id}
- Product: {order.product.name}
- Quantity: {order.quantity} {order.product.unit}
- Total Amount: ₹{order.total_price}
- Customer: {order.customer.username}
- Payment Method: {payment_method}

Please update the order status in your dashboard.

Thank you,
GreenCart Team
'''
            send_mail(
                farmer_subject,
                farmer_message,
                settings.DEFAULT_FROM_EMAIL,
                [order.product.farmer.email],
                fail_silently=True,
            )
            
        except Exception as e:
            print(f"Failed to send email to farmer: {e}")
        
        try:
            # Email to customer
            customer_subject = f'✅ Order Confirmation - Order #{order.id}'
            customer_message = f'''
Hello {order.customer.username},

Thank you for your order on GreenCart! Here are your order details:

Order Details:
- Order ID: #{order.id}
- Product: {order.product.name}
- Quantity: {order.quantity} {order.product.unit}
- Total Amount: ₹{order.total_price}
- Farmer: {order.product.farmer.username}
- Payment Method: {payment_method}
- Shipping Address: {order.shipping_address}

You can track your order status in your dashboard.

Thank you for shopping with us!
GreenCart Team
'''
            send_mail(
                customer_subject,
                customer_message,
                settings.DEFAULT_FROM_EMAIL,
                [order.customer.email],
                fail_silently=True,
            )
            
        except Exception as e:
            print(f"Failed to send email to customer: {e}")

# Other views (add_to_cart, remove_from_cart, etc.)
@login_required
def add_to_cart(request, product_id):
    user_profile = get_object_or_404(UserProfile, user=request.user)
    if user_profile.role != 'customer':
        messages.error(request, 'Access denied')
        return redirect('dashboard')
    
    product = get_object_or_404(Product, id=product_id, is_available=True)
    cart_item, created = Cart.objects.get_or_create(
        customer=request.user,
        product=product,
        defaults={'quantity': 1}
    )
    
    if not created:
        cart_item.quantity += 1
        cart_item.save()
    
    messages.success(request, 'Product added to cart!')
    return redirect('customer_dashboard')

@login_required
def remove_from_cart(request, cart_id):
    user_profile = get_object_or_404(UserProfile, user=request.user)
    if user_profile.role != 'customer':
        messages.error(request, 'Access denied')
        return redirect('dashboard')
    
    cart_item = get_object_or_404(Cart, id=cart_id, customer=request.user)
    cart_item.delete()
    messages.success(request, 'Item removed from cart!')
    return redirect('view_cart')

@login_required
def update_cart_quantity(request, cart_id):
    user_profile = get_object_or_404(UserProfile, user=request.user)
    if user_profile.role != 'customer':
        messages.error(request, 'Access denied')
        return redirect('dashboard')
    
    cart_item = get_object_or_404(Cart, id=cart_id, customer=request.user)
    
    if request.method == 'POST':
        quantity = int(request.POST.get('quantity', 1))
        if quantity > 0:
            cart_item.quantity = quantity
            cart_item.save()
            messages.success(request, 'Cart updated!')
        else:
            cart_item.delete()
            messages.success(request, 'Item removed from cart!')
    
    return redirect('view_cart')

@login_required
def order_history(request):
    user_profile = get_object_or_404(UserProfile, user=request.user)
    if user_profile.role != 'customer':
        messages.error(request, 'Access denied')
        return redirect('dashboard')
    
    orders = Order.objects.filter(customer=request.user).order_by('-ordered_at')
    return render(request, 'marketplace/order_history.html', {'orders': orders})
@login_required
def pending_farmers(request):
    try:
        user_profile = UserProfile.objects.get(user=request.user)
        if user_profile.role != 'admin':
            messages.error(request, 'Access denied. Admin privileges required.')
            return redirect('dashboard')
    except UserProfile.DoesNotExist:
        messages.error(request, 'User profile not found.')
        return redirect('dashboard')
    
    pending_farmers = UserProfile.objects.filter(role='farmer', is_approved=False)
    return render(request, 'marketplace/pending_farmers.html', {'pending_farmers': pending_farmers})

@login_required
def approve_farmer(request, farmer_id):
    try:
        user_profile = UserProfile.objects.get(user=request.user)
        if user_profile.role != 'admin':
            messages.error(request, 'Access denied. Admin privileges required.')
            return redirect('dashboard')
    except UserProfile.DoesNotExist:
        messages.error(request, 'User profile not found.')
        return redirect('dashboard')
    
    farmer_profile = get_object_or_404(UserProfile, id=farmer_id, role='farmer')
    farmer_profile.is_approved = True
    farmer_profile.save()
    
    messages.success(request, f'Farmer {farmer_profile.user.username} has been approved and can now login.')
    return redirect('pending_farmers')

@login_required
def add_product(request):
    user_profile = get_object_or_404(UserProfile, user=request.user)
    if user_profile.role != 'farmer' or not user_profile.is_approved:
        messages.error(request, 'Access denied or account not approved')
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = ProductForm(request.POST)
        if form.is_valid():
            product = form.save(commit=False)
            product.farmer = request.user
            product.save()
            messages.success(request, 'Product added successfully!')
            return redirect('farmer_dashboard')
    else:
        form = ProductForm()
    
    return render(request, 'marketplace/add_product.html', {'form': form})

@login_required
def edit_product(request, product_id):
    user_profile = get_object_or_404(UserProfile, user=request.user)
    if user_profile.role != 'farmer' or not user_profile.is_approved:
        messages.error(request, 'Access denied or account not approved')
        return redirect('dashboard')
    
    product = get_object_or_404(Product, id=product_id, farmer=request.user)
    
    if request.method == 'POST':
        form = ProductForm(request.POST, instance=product)
        if form.is_valid():
            form.save()
            messages.success(request, 'Product updated successfully!')
            return redirect('farmer_dashboard')
    else:
        form = ProductForm(instance=product)
    
    return render(request, 'marketplace/edit_product.html', {'form': form, 'product': product})

@login_required
def delete_product(request, product_id):
    user_profile = get_object_or_404(UserProfile, user=request.user)
    if user_profile.role != 'farmer' or not user_profile.is_approved:
        messages.error(request, 'Access denied or account not approved')
        return redirect('dashboard')
    
    product = get_object_or_404(Product, id=product_id, farmer=request.user)
    
    if request.method == 'POST':
        product_name = product.name
        product.delete()
        messages.success(request, f'Product "{product_name}" deleted successfully!')
        return redirect('farmer_dashboard')
    
    return render(request, 'marketplace/delete_product.html', {'product': product})

# @login_required
# def sales_report(request):
#     user_profile = get_object_or_404(UserProfile, user=request.user)
#     if user_profile.role != 'farmer' or not user_profile.is_approved:
#         messages.error(request, 'Access denied or account not approved')
#         return redirect('dashboard')
    
#     # Get farmer's products and orders
#     products = Product.objects.filter(farmer=request.user)
#     orders = Order.objects.filter(product__farmer=request.user)
    
#     # Sales statistics
#     total_sales = orders.aggregate(total=Sum('total_price'))['total'] or 0
#     total_orders = orders.count()
#     delivered_orders = orders.filter(status='delivered').count()
#     pending_orders = orders.filter(status='pending').count()
    
#     # Product-wise sales
#     product_sales = orders.values(
#         'product__name', 
#         'product__unit'
#     ).annotate(
#         total_quantity=Sum('quantity'),
#         total_revenue=Sum('total_price'),
#         order_count=Count('id')
#     ).order_by('-total_revenue')
    
#     # Monthly sales (simplified)
#     monthly_sales = orders.extra(
#         {'month': "strftime('%%Y-%%m', ordered_at)"}
#     ).values('month').annotate(
#         monthly_total=Sum('total_price'),
#         order_count=Count('id')
#     ).order_by('-month')
    
#     context = {
#         'total_sales': total_sales,
#         'total_orders': total_orders,
#         'delivered_orders': delivered_orders,
#         'pending_orders': pending_orders,
#         'product_sales': product_sales,
#         'monthly_sales': monthly_sales,
#         'products': products.count(),
#     }
#     return render(request, 'marketplace/sales_report.html', context)

# @login_required
# def sales_report(request):
#     user_profile = get_object_or_404(UserProfile, user=request.user)
#     if user_profile.role != 'farmer' or not user_profile.is_approved:
#         messages.error(request, 'Access denied or account not approved')
#         return redirect('dashboard')
    
#     # Get farmer's products and orders
#     products = Product.objects.filter(farmer=request.user)
#     orders = Order.objects.filter(product__farmer=request.user)
    
#     # Sales statistics
#     total_sales = orders.aggregate(total=Sum('total_price'))['total'] or 0
#     total_orders = orders.count()
#     delivered_orders = orders.filter(status='delivered').count()
#     pending_orders = orders.filter(status='pending').count()
    
#     # Product-wise sales
#     product_sales = orders.values(
#         'product__name', 
#         'product__unit'
#     ).annotate(
#         total_quantity=Sum('quantity'),
#         total_revenue=Sum('total_price'),
#         order_count=Count('id')
#     ).order_by('-total_revenue')
    
#     context = {
#         'total_sales': total_sales,
#         'total_orders': total_orders,
#         'delivered_orders': delivered_orders,
#         'pending_orders': pending_orders,
#         'product_sales': product_sales,
#         'products': products.count(),
#     }
#     return render(request, 'marketplace/sales_report.html', context)
@login_required
def sales_report(request):
    user_profile = get_object_or_404(UserProfile, user=request.user)
    if user_profile.role != 'farmer' or not user_profile.is_approved:
        messages.error(request, 'Access denied or account not approved')
        return redirect('dashboard')
    
    # Get farmer's products and orders
    products = Product.objects.filter(farmer=request.user)
    orders = Order.objects.filter(product__farmer=request.user)
    
    # Sales statistics
    total_sales = orders.aggregate(total=Sum('total_price'))['total'] or 0
    total_orders = orders.count()
    delivered_orders = orders.filter(status='delivered').count()
    pending_orders = orders.filter(status='pending').count()
    
    # Product-wise sales
    product_sales = orders.values(
        'product__name', 
        'product__unit'
    ).annotate(
        total_quantity=Sum('quantity'),
        total_revenue=Sum('total_price'),
        order_count=Count('id')
    ).order_by('-total_revenue')
    
    # Calculate totals for product sales
    total_quantity = sum(item['total_quantity'] for item in product_sales)
    total_revenue = sum(item['total_revenue'] for item in product_sales)
    total_product_orders = sum(item['order_count'] for item in product_sales)
    
    # Calculate success rate
    success_rate = (delivered_orders / total_orders * 100) if total_orders > 0 else 0
    
    context = {
        'total_sales': total_sales,
        'total_orders': total_orders,
        'delivered_orders': delivered_orders,
        'pending_orders': pending_orders,
        'product_sales': product_sales,
        'products': products.count(),
        'total_quantity': total_quantity,
        'total_revenue': total_revenue,
        'total_product_orders': total_product_orders,
        'success_rate': success_rate,
        'other_orders': total_orders - delivered_orders - pending_orders,
    }
    return render(request, 'marketplace/sales_report.html', context)
@login_required
def download_sales_report_pdf(request):
    user_profile = get_object_or_404(UserProfile, user=request.user)
    if user_profile.role != 'farmer' or not user_profile.is_approved:
        messages.error(request, 'Access denied or account not approved')
        return redirect('dashboard')
    
    # Create a file-like buffer to receive PDF data
    buffer = io.BytesIO()
    
    # Create the PDF object, using the buffer as its "file"
    doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=72, leftMargin=72, topMargin=72, bottomMargin=18)
    
    # Container for the 'Flowable' objects
    elements = []
    
    # Get farmer's data
    products = Product.objects.filter(farmer=request.user)
    orders = Order.objects.filter(product__farmer=request.user)
    
    # Sales statistics
    total_sales = orders.aggregate(total=Sum('total_price'))['total'] or 0
    total_orders = orders.count()
    delivered_orders = orders.filter(status='delivered').count()
    pending_orders = orders.filter(status='pending').count()
    
    # Product-wise sales
    product_sales = orders.values(
        'product__name', 
        'product__unit'
    ).annotate(
        total_quantity=Sum('quantity'),
        total_revenue=Sum('total_price'),
        order_count=Count('id')
    ).order_by('-total_revenue')
    
    # Styles
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=18,
        spaceAfter=30,
        alignment=1,  # Center alignment
        textColor=colors.darkgreen
    )
    
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=14,
        spaceAfter=12,
        textColor=colors.darkblue
    )
    
    normal_style = styles["Normal"]
    
    # Title
    title = Paragraph("Sales Report - GreenCart", title_style)
    elements.append(title)
    
    # Farmer Info
    farmer_info = Paragraph(f"<b>Farmer:</b> {request.user.username}", normal_style)
    elements.append(farmer_info)
    
    date_info = Paragraph(f"<b>Report Date:</b> {datetime.now().strftime('%Y-%m-%d %H:%M')}", normal_style)
    elements.append(date_info)
    
    elements.append(Spacer(1, 20))
    
    # Sales Summary
    summary_heading = Paragraph("Sales Summary", heading_style)
    elements.append(summary_heading)
    
    summary_data = [
        ['Total Sales', f'₹{total_sales:.2f}'],
        ['Total Orders', str(total_orders)],
        ['Delivered Orders', str(delivered_orders)],
        ['Pending Orders', str(pending_orders)],
        ['Success Rate', f'{(delivered_orders/total_orders*100):.1f}%' if total_orders > 0 else '0%']
    ]
    
    summary_table = Table(summary_data, colWidths=[3*inch, 2*inch])
    summary_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.lightblue),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    elements.append(summary_table)
    
    elements.append(Spacer(1, 20))
    
    # Product-wise Sales
    if product_sales:
        product_heading = Paragraph("Product-wise Sales Performance", heading_style)
        elements.append(product_heading)
        
        # Table header
        product_data = [['Product', 'Unit', 'Quantity Sold', 'Revenue', 'Orders']]
        
        # Table rows
        for product in product_sales:
            product_data.append([
                product['product__name'],
                product['product__unit'],
                str(product['total_quantity']),
                f'₹{product["total_revenue"]:.2f}',
                str(product['order_count'])
            ])
        
        # Add total row
        product_data.append([
            '<b>TOTAL</b>',
            '',
            f'<b>{sum(p["total_quantity"] for p in product_sales)}</b>',
            f'<b>₹{sum(p["total_revenue"] for p in product_sales):.2f}</b>',
            f'<b>{sum(p["order_count"] for p in product_sales)}</b>'
        ])
        
        product_table = Table(product_data, colWidths=[2*inch, 1*inch, 1.2*inch, 1.2*inch, 1*inch])
        product_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.darkgreen),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -2), colors.lightgrey),
            ('BACKGROUND', (0, -1), (-1, -1), colors.lightblue),
            ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        elements.append(product_table)
    else:
        no_data = Paragraph("No sales data available", normal_style)
        elements.append(no_data)
    
    elements.append(Spacer(1, 20))
    
    # Order Status Distribution
    status_heading = Paragraph("Order Status Distribution", heading_style)
    elements.append(status_heading)
    
    status_data = [
        ['Status', 'Count', 'Percentage'],
        ['Delivered', str(delivered_orders), f'{(delivered_orders/total_orders*100):.1f}%' if total_orders > 0 else '0%'],
        ['Pending', str(pending_orders), f'{(pending_orders/total_orders*100):.1f}%' if total_orders > 0 else '0%'],
        ['Other', str(total_orders - delivered_orders - pending_orders), f'{((total_orders - delivered_orders - pending_orders)/total_orders*100):.1f}%' if total_orders > 0 else '0%']
    ]
    
    status_table = Table(status_data, colWidths=[2*inch, 1.5*inch, 1.5*inch])
    status_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.darkblue),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.aliceblue),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    elements.append(status_table)
    
    # Footer
    elements.append(Spacer(1, 30))
    footer = Paragraph(f"Generated on {datetime.now().strftime('%Y-%m-%d at %H:%M')} • GreenCart Marketplace", normal_style)
    elements.append(footer)
    
    # Build PDF
    doc.build(elements)
    
    # File response
    buffer.seek(0)
    response = HttpResponse(buffer, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="sales_report_{datetime.now().strftime("%Y%m%d_%H%M")}.pdf"'
    
    return response

@login_required
def update_order_status(request, order_id):
    user_profile = get_object_or_404(UserProfile, user=request.user)
    if user_profile.role != 'farmer' or not user_profile.is_approved:
        messages.error(request, 'Access denied or account not approved')
        return redirect('dashboard')
    
    order = get_object_or_404(Order, id=order_id, product__farmer=request.user)
    
    if request.method == 'POST':
        form = OrderStatusForm(request.POST, instance=order)
        if form.is_valid():
            form.save()
            
            # Send status update email to customer
            try:
                send_mail(
                    f'Order Status Update - #{order.id}',
                    f'Your order status has been updated to: {order.get_status_display()}',
                    settings.DEFAULT_FROM_EMAIL,
                    [order.customer.email],
                    fail_silently=True,
                )
            except:
                pass
            
            messages.success(request, 'Order status updated successfully!')
            return redirect('farmer_dashboard')
    else:
        form = OrderStatusForm(instance=order)
    
    return render(request, 'marketplace/update_order_status.html', {'form': form, 'order': order})
# @login_required
# def customer_dashboard(request):
#     user_profile = get_object_or_404(UserProfile, user=request.user)
#     if user_profile.role != 'customer':
#         messages.error(request, 'Access denied')
#         return redirect('dashboard')
    
#     # Get search query
#     search_query = request.GET.get('search', '')
    
#     # Filter products based on search
#     products = Product.objects.filter(is_available=True)
#     if search_query:
#         products = products.filter(name__icontains=search_query)
    
#     orders = Order.objects.filter(customer=request.user)
    
#     # Calculate statistics for the dashboard
#     total_products = products.count()
#     total_orders = orders.count()
#     pending_orders = orders.filter(status='pending').count()
    
#     # Get cart count
#     cart_count = Cart.objects.filter(customer=request.user).count()
    
#     context = {
#         'products': products,
#         'orders': orders,
#         'total_products': total_products,
#         'total_orders': total_orders,
#         'pending_orders': pending_orders,
#         'cart_count': cart_count,
#         'search_query': search_query,  # Pass search query to template
#     }
#     return render(request, 'marketplace/customer_dashboard.html', context)
@login_required
def view_all_orders(request):
    user_profile = get_object_or_404(UserProfile, user=request.user)
    if user_profile.role != 'farmer' or not user_profile.is_approved:
        messages.error(request, 'Access denied or account not approved')
        return redirect('dashboard')
    
    orders = Order.objects.filter(product__farmer=request.user).order_by('-ordered_at')
    
    # Filter orders by status if provided
    status_filter = request.GET.get('status', '')
    if status_filter:
        orders = orders.filter(status=status_filter)
    
    context = {
        'orders': orders,
        'status_filter': status_filter,
        'total_orders': orders.count(),
    }
    return render(request, 'marketplace/view_all_orders.html', context)
@login_required
def product_detail(request, product_id):
    product = get_object_or_404(Product, id=product_id, is_available=True)
    return render(request, 'marketplace/product_detail.html', {'product': product})

@login_required
def place_order(request):
    user_profile = get_object_or_404(UserProfile, user=request.user)
    if user_profile.role != 'customer':
        messages.error(request, 'Access denied')
        return redirect('dashboard')
    
    cart_items = Cart.objects.filter(customer=request.user)
    
    if not cart_items:
        messages.error(request, 'Your cart is empty')
        return redirect('view_cart')
    
    # Check stock availability
    for cart_item in cart_items:
        if cart_item.quantity > cart_item.product.quantity:
            messages.error(request, f'Not enough quantity for {cart_item.product.name}')
            return redirect('view_cart')
    
    total_amount = sum(item.product.price * item.quantity for item in cart_items)
    
    context = {
        'cart_items': cart_items,
        'total_amount': total_amount,
        'cart_count': cart_items.count(),
    }
    return render(request, 'marketplace/payment_options.html', context)
@login_required
def payment_success(request):
    messages.success(request, 'Payment successful! Your order has been placed.')
    return redirect('customer_dashboard')
@login_required
def payment_failed(request):
    messages.error(request, 'Payment failed. Please try again.')
    return redirect('view_cart')
