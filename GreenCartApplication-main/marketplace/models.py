from django.db import models
from django.contrib.auth.models import User
class Product(models.Model):
    farmer = models.ForeignKey(User, on_delete=models.CASCADE)
    name = models.CharField(max_length=255)
    description = models.TextField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    quantity = models.IntegerField()
    unit = models.CharField(max_length=50, default='kg')
    is_available = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

    def get_icon(self):
        """Return appropriate icon based on product name"""
        name_lower = self.name.lower()
        
        if any(word in name_lower for word in ['tomato', 'carrot', 'potato', 'onion', 'garlic', 'ginger']):
            return 'carrot'
        elif any(word in name_lower for word in ['apple', 'banana', 'orange', 'mango', 'grape', 'berry']):
            return 'apple-alt'
        elif any(word in name_lower for word in ['rice', 'wheat', 'flour', 'grain', 'cereal']):
            return 'wheat'
        elif any(word in name_lower for word in ['milk', 'cheese', 'butter', 'curd', 'yogurt']):
            return 'cheese'
        elif any(word in name_lower for word in ['chicken', 'meat', 'mutton', 'fish']):
            return 'drumstick-bite'
        elif any(word in name_lower for word in ['egg', 'eggs']):
            return 'egg'
        elif any(word in name_lower for word in ['honey']):
            return 'honey-pot'
        elif any(word in name_lower for word in ['leafy', 'spinach', 'coriander', 'mint']):
            return 'leaf'
        else:
            return 'shopping-basket'  # default icon

    @property
    def status_color(self):
        """Return color based on product availability and quantity"""
        if not self.is_available:
            return 'danger'
        elif self.quantity < 10:
            return 'warning'
        else:
            return 'success'

# class Order(models.Model):
#     STATUS_CHOICES = (
#         ('pending', 'Pending'),
#         ('confirmed', 'Confirmed'),
#         ('shipped', 'Shipped'),
#         ('out_for_delivery', 'Out for Delivery'),
#         ('delivered', 'Delivered'),
#         ('cancelled', 'Cancelled'),
#     )
    
#     customer = models.ForeignKey(User, on_delete=models.CASCADE)
#     product = models.ForeignKey(Product, on_delete=models.CASCADE)
#     quantity = models.IntegerField()
#     total_price = models.DecimalField(max_digits=10, decimal_places=2)
#     status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
#     shipping_address = models.TextField()
#     ordered_at = models.DateTimeField(auto_now_add=True)
#     updated_at = models.DateTimeField(auto_now=True)

#     def __str__(self):
#         return f"Order #{self.id} - {self.product.name}"
# class Order(models.Model):
#     STATUS_CHOICES = (
#         ('pending', 'Pending'),
#         ('confirmed', 'Confirmed'),
#         ('shipped', 'Shipped'),
#         ('out_for_delivery', 'Out for Delivery'),
#         ('delivered', 'Delivered'),
#         ('cancelled', 'Cancelled'),
#     )
    
#     PAYMENT_METHODS = (
#         ('upi', 'UPI'),
#         ('card', 'Credit/Debit Card'),
#         ('netbanking', 'Net Banking'),
#         ('wallet', 'Digital Wallet'),
#         ('cod', 'Cash on Delivery'),
#     )
    
#     customer = models.ForeignKey(User, on_delete=models.CASCADE)
#     product = models.ForeignKey(Product, on_delete=models.CASCADE)
#     quantity = models.IntegerField()
#     total_price = models.DecimalField(max_digits=10, decimal_places=2)
#     status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
#     payment_method = models.CharField(max_length=20, choices=PAYMENT_METHODS, default='upi')
#     shipping_address = models.TextField()
#     ordered_at = models.DateTimeField(auto_now_add=True)
#     updated_at = models.DateTimeField(auto_now=True)

#     def __str__(self):
#         return f"Order #{self.id} - {self.product.name}"
class Order(models.Model):
    PAYMENT_METHODS = [
        ('upi', 'UPI'),
        ('card', 'Credit/Debit Card'),
        ('netbanking', 'Net Banking'),
        ('wallet', 'Wallet'),
    ]
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('shipped', 'Shipped'),
        ('delivered', 'Delivered'),
        ('cancelled', 'Cancelled'),
    ]
    
    customer = models.ForeignKey(User, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField()
    total_price = models.DecimalField(max_digits=10, decimal_places=2)
    shipping_address = models.TextField()
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHODS, default='upi')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    ordered_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Order #{self.id} - {self.product.name}"
    @property
    def status_color(self):
        """Return color based on order status"""
        color_map = {
            'pending': 'warning',
            'confirmed': 'info',
            'shipped': 'primary',
            'out_for_delivery': 'info',
            'delivered': 'success',
            'cancelled': 'danger',
        }
        return color_map.get(self.status, 'secondary')

class Cart(models.Model):
    customer = models.ForeignKey(User, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.IntegerField(default=1)
    added_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('customer', 'product')

    def __str__(self):
        return f"{self.customer.username}'s cart - {self.product.name}"
    customer = models.ForeignKey(User, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.IntegerField(default=1)
    added_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('customer', 'product')