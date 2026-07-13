from django.urls import path
from . import views

urlpatterns = [
    # Admin URLs
    path('admin/dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('admin/pending-farmers/', views.pending_farmers, name='pending_farmers'),
    path('admin/approve-farmer/<int:farmer_id>/', views.approve_farmer, name='approve_farmer'),
    
    # Farmer URLs
    path('farmer/dashboard/', views.farmer_dashboard, name='farmer_dashboard'),
    path('farmer/add-product/', views.add_product, name='add_product'),
    path('farmer/edit-product/<int:product_id>/', views.edit_product, name='edit_product'),
    path('farmer/delete-product/<int:product_id>/', views.delete_product, name='delete_product'),
    path('farmer/sales-report/', views.sales_report, name='sales_report'),
    path('farmer/update-order-status/<int:order_id>/', views.update_order_status, name='update_order_status'),
    path('farmer/all-orders/', views.view_all_orders, name='view_all_orders'),  # Add this line
   path('farmer/sales-report/download-pdf/', views.download_sales_report_pdf, name='download_sales_report_pdf'),
    # Customer URLs
    path('customer/dashboard/', views.customer_dashboard, name='customer_dashboard'),
    path('customer/product/<int:product_id>/', views.product_detail, name='product_detail'),
    path('customer/add-to-cart/<int:product_id>/', views.add_to_cart, name='add_to_cart'),
    path('customer/remove-from-cart/<int:cart_id>/', views.remove_from_cart, name='remove_from_cart'),
    path('customer/update-cart-quantity/<int:cart_id>/', views.update_cart_quantity, name='update_cart_quantity'),
    path('customer/place-order/', views.place_order, name='place_order'),
    path('customer/order-history/', views.order_history, name='order_history'),
       path('customer/process-payment/', views.process_payment, name='process_payment'),
    path('customer/payment-success/', views.payment_success, name='payment_success'),
    path('customer/payment-failed/', views.payment_failed, name='payment_failed'),
    path('payment/', views.payment_page, name='payment_page'),
    
    
    path('customer/cart/', views.view_cart, name='view_cart'),
    path('customer/order-history/', views.order_history, name='order_history'),
]