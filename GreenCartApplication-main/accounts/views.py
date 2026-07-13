# from django.shortcuts import render, redirect
# from django.contrib.auth import login, authenticate
# from django.contrib.auth.decorators import login_required
# from django.contrib import messages
# from django.contrib.auth.views import PasswordResetView
# from django.contrib.auth.models import User
# from django.urls import reverse_lazy
# from .models import UserProfile, FarmerProfile, CustomerProfile
# from django.contrib.auth.tokens import default_token_generator

# class PlainTextPasswordResetView(PasswordResetView):
#     template_name = 'accounts/password_reset.html'
#     email_template_name = 'accounts/password_reset_email.txt'
#     subject_template_name = 'accounts/password_reset_subject.txt'
#     success_url = reverse_lazy('password_reset_done')
    
#     def form_valid(self, form):
#         opts = {
#             'use_https': self.request.is_secure(),
#             'token_generator': default_token_generator,
#             'from_email': None,
#             'email_template_name': self.email_template_name,
#             'subject_template_name': self.subject_template_name,
#             'request': self.request,
#             'html_email_template_name': None,  # Disable HTML
#             'extra_email_context': None,
#         }
#         form.save(**opts)
#         return super().form_valid(form)

# def home(request):
#     return render(request, 'base.html')

# def signup(request):
#     if request.method == 'POST':
#         username = request.POST['username']
#         email = request.POST['email']
#         password1 = request.POST['password1']
#         password2 = request.POST['password2']
#         role = request.POST['role']
#         phone_number = request.POST.get('phone_number', '')
#         address = request.POST.get('address', '')
        
#         # Basic validation
#         if password1 != password2:
#             messages.error(request, 'Passwords do not match.')
#             return render(request, 'accounts/signup.html')
        
#         if User.objects.filter(username=username).exists():
#             messages.error(request, 'Username already exists.')
#             return render(request, 'accounts/signup.html')
        
#         # Create User
#         user = User.objects.create_user(
#             username=username,
#             email=email,
#             password=password1
#         )
        
#         # Create UserProfile
#         user_profile = UserProfile.objects.create(
#             user=user,
#             role=role,
#             phone_number=phone_number,
#             address=address,
#             is_approved=(role == 'customer')  # Auto-approve customers
#         )
        
#         # Create specific profile based on role
#         if role == 'farmer':
#             FarmerProfile.objects.create(
#                 user_profile=user_profile,
#                 farm_name=f"{user.username}'s Farm",
#                 farm_location=address,
#                 farm_description="Farm description to be updated."
#             )
#             messages.success(request, 'Farmer account created! Waiting for admin approval.')
#         elif role == 'customer':
#             CustomerProfile.objects.create(
#                 user_profile=user_profile,
#                 shipping_address=address
#             )
#             messages.success(request, 'Customer account created successfully! You can now login.')
        
#         return redirect('login')
    
#     return render(request, 'accounts/signup.html')

# def user_login(request):
#     if request.method == 'POST':
#         username = request.POST['username']
#         password = request.POST['password']
#         user = authenticate(request, username=username, password=password)
        
#         if user is not None:
#             # Check if user has a profile
#             try:
#                 user_profile = UserProfile.objects.get(user=user)
                
#                 # Check if farmer is approved
#                 if user_profile.role == 'farmer' and not user_profile.is_approved:
#                     messages.error(request, 'Your farmer account is pending approval from admin.')
#                     return render(request, 'accounts/login.html')
                
#             except UserProfile.DoesNotExist:
#                 # If no profile exists, create a default customer profile
#                 user_profile = UserProfile.objects.create(
#                     user=user,
#                     role='customer',
#                     is_approved=True
#                 )
#                 CustomerProfile.objects.create(
#                     user_profile=user_profile,
#                     shipping_address="Please update your shipping address"
#                 )
            
#             login(request, user)
#             return redirect('dashboard')
#         else:
#             messages.error(request, 'Invalid username or password.')
    
#     return render(request, 'accounts/login.html')

# @login_required
# def dashboard(request):
#     try:
#         user_profile = UserProfile.objects.get(user=request.user)
        
#         # Debug information
#         print(f"User: {request.user.username}, Role: {user_profile.role}, Approved: {user_profile.is_approved}")
        
#         if user_profile.role == 'admin':
#             return redirect('admin_dashboard')
#         elif user_profile.role == 'farmer':
#             if user_profile.is_approved:
#                 return redirect('farmer_dashboard')
#             else:
#                 messages.error(request, 'Your farmer account is pending approval.')
#                 return render(request, 'accounts/login.html')
#         elif user_profile.role == 'customer':
#             return redirect('customer_dashboard')
            
#     except UserProfile.DoesNotExist:
#         # Create default profile if it doesn't exist
#         user_profile = UserProfile.objects.create(
#             user=request.user,
#             role='customer',
#             is_approved=True
#         )
#         CustomerProfile.objects.create(
#             user_profile=user_profile,
#             shipping_address="Please update your shipping address"
#         )
#         return redirect('customer_dashboard')
    
#     messages.error(request, 'Unable to determine your role. Please contact admin.')
#     return redirect('home')
from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.views import PasswordResetView
from django.contrib.auth.models import User
from django.urls import reverse_lazy
from .models import UserProfile, FarmerProfile, CustomerProfile
from django.contrib.auth.tokens import default_token_generator
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.utils.http import urlsafe_base64_encode
from django.utils.encoding import force_bytes
from django.conf import settings

class CustomPasswordResetView(PasswordResetView):
    template_name = 'accounts/password_reset.html'
    email_template_name = 'accounts/password_reset_email.txt'
    subject_template_name = 'accounts/password_reset_subject.txt'
    success_url = reverse_lazy('password_reset_done')
    
    def form_valid(self, form):
        email = form.cleaned_data['email']
        
        # Check if email exists in the system
        if not User.objects.filter(email=email).exists():
            messages.error(self.request, 'This email address is not registered with GreenCart. Please check your email or sign up for a new account.')
            return self.form_invalid(form)
        
        # If email exists, proceed with password reset
        opts = {
            'use_https': self.request.is_secure(),
            'token_generator': default_token_generator,
            'from_email': settings.DEFAULT_FROM_EMAIL,
            'email_template_name': self.email_template_name,
            'subject_template_name': self.subject_template_name,
            'request': self.request,
            'html_email_template_name': None,
            'extra_email_context': None,
        }
        form.save(**opts)
        return super().form_valid(form)
    
    def form_invalid(self, form):
        # Add custom error handling if needed
        return self.render_to_response(self.get_context_data(form=form))

def home(request):
    return render(request, 'base.html')

def signup(request):
    if request.method == 'POST':
        username = request.POST['username']
        email = request.POST['email']
        password1 = request.POST['password1']
        password2 = request.POST['password2']
        role = request.POST['role']
        phone_number = request.POST.get('phone_number', '')
        address = request.POST.get('address', '')
        
        # Basic validation
        if password1 != password2:
            messages.error(request, 'Passwords do not match.')
            return render(request, 'accounts/signup.html')
        
        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists.')
            return render(request, 'accounts/signup.html')
        
        if User.objects.filter(email=email).exists():
            messages.error(request, 'Email address already registered.')
            return render(request, 'accounts/signup.html')
        
        # Create User
        user = User.objects.create_user(
            username=username,
            email=email,
            password=password1
        )
        
        # Create UserProfile
        user_profile = UserProfile.objects.create(
            user=user,
            role=role,
            phone_number=phone_number,
            address=address,
            is_approved=(role == 'customer')  # Auto-approve customers
        )
        
        # Create specific profile based on role
        if role == 'farmer':
            FarmerProfile.objects.create(
                user_profile=user_profile,
                farm_name=f"{user.username}'s Farm",
                farm_location=address,
                farm_description="Farm description to be updated."
            )
            messages.success(request, 'Farmer account created! Waiting for admin approval.')
        elif role == 'customer':
            CustomerProfile.objects.create(
                user_profile=user_profile,
                shipping_address=address
            )
            messages.success(request, 'Customer account created successfully! You can now login.')
        
        return redirect('login')
    
    return render(request, 'accounts/signup.html')

# def user_login(request):
#     if request.method == 'POST':
#         username = request.POST['username']
#         password = request.POST['password']
#         user = authenticate(request, username=username, password=password)
        
#         if user is not None:
#             # Check if user has a profile
#             try:
#                 user_profile = UserProfile.objects.get(user=user)
                
#                 # Check if farmer is approved
#                 if user_profile.role == 'farmer' and not user_profile.is_approved:
#                     messages.error(request, 'Your farmer account is pending approval from admin.')
#                     return render(request, 'accounts/login.html')
                
#             except UserProfile.DoesNotExist:
#                 # If no profile exists, create a default customer profile
#                 user_profile = UserProfile.objects.create(
#                     user=user,
#                     role='customer',
#                     is_approved=True
#                 )
#                 CustomerProfile.objects.create(
#                     user_profile=user_profile,
#                     shipping_address="Please update your shipping address"
#                 )
            
#             login(request, user)
#             return redirect('dashboard')
#         else:
#             messages.error(request, 'Invalid username or password.')
    
#     return render(request, 'accounts/login.html')

def user_login(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            # Auto-create admin profile for superusers
            if user.is_superuser:
                create_admin_profile(user)
            
            # Check if user has a profile
            try:
                user_profile = UserProfile.objects.get(user=user)
                
                # Check if farmer is approved
                if user_profile.role == 'farmer' and not user_profile.is_approved:
                    messages.error(request, 'Your farmer account is pending approval from admin.')
                    return render(request, 'accounts/login.html')
                
            except UserProfile.DoesNotExist:
                # Create default customer profile for regular users
                user_profile = UserProfile.objects.create(
                    user=user,
                    role='customer',
                    is_approved=True
                )
                CustomerProfile.objects.create(
                    user_profile=user_profile,
                    shipping_address="Please update your shipping address"
                )
            
            login(request, user)
            return redirect('dashboard')
        else:
            messages.error(request, 'Invalid username or password.')
    
    return render(request, 'accounts/login.html')
@login_required
def dashboard(request):
    try:
        user_profile = UserProfile.objects.get(user=request.user)
        
        # Debug information
        print(f"User1: {request.user.username}, Role: {user_profile.role}, Approved: {user_profile.is_approved}")
        
        if user_profile.role == 'admin':
            return redirect('admin_dashboard')
        elif user_profile.role == 'farmer':
            if user_profile.is_approved:
                return redirect('farmer_dashboard')
            else:
                messages.error(request, 'Your farmer account is pending approval.')
                return render(request, 'accounts/login.html')
        elif user_profile.role == 'customer':
            return redirect('customer_dashboard')
            
    except UserProfile.DoesNotExist:
        # Check if user is superuser (admin)
        if request.user.is_superuser:
            # Create admin profile for superuser
            user_profile = UserProfile.objects.create(
                user=request.user,
                role='admin',
                is_approved=True
            )
            return redirect('admin_dashboard')
        else:
            # Create default customer profile for regular users
            user_profile = UserProfile.objects.create(
                user=request.user,
                role='customer',
                is_approved=True
            )
            CustomerProfile.objects.create(
                user_profile=user_profile,
                shipping_address="Please update your shipping address"
            )
            return redirect('customer_dashboard')
    
    messages.error(request, 'Unable to determine your role. Please contact admin.')
    return redirect('home')

def create_admin_profile(user):
    """Create admin profile for superusers automatically"""
    if user.is_superuser and not UserProfile.objects.filter(user=user).exists():
        UserProfile.objects.create(
            user=user,
            role='admin',
            is_approved=True,
            phone_number='',
            address='Admin Address'
        )
        return True
    return False