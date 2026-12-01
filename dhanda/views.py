from django.http import HttpResponseForbidden
from django.shortcuts import render,redirect,get_object_or_404
from django.contrib.auth import authenticate,login,logout
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from datetime import timedelta
from .models import Product,SalesItem,Sales
import json
import uuid
from decimal import Decimal
from django.db import transaction
from django.contrib import messages
from .form import RegistrationForm,ProductForm,SalesForm
from django.db import models

# Create your views here.
def home(request):
    return render(request,'home.html')

def user_login(request):
    if request.method=='GET':
     return render(request,'login.html')
    if request.method=='POST':
       username=request.POST.get('username')
       password=request.POST.get('password')

       user=authenticate(request,username=username,password=password)

       if user is not None:
          login(request,user)
          messages.success(request,'login success!')
          return redirect('product')
       else:
          messages.error(request, 'invalid username or password')
          return render(request,'login.html')

@login_required(login_url='login') 
def user_logout(request):
   logout(request)
   return render(request,'home.html')



def user_register(request):
    form= RegistrationForm() #empty object
    if request.method=='GET':
     return render(request,'register.html',{'form':form})

    if request.method=='POST':
        form=RegistrationForm(request.POST)
        if form.is_valid():
           form.save()
           return redirect('login')
        else:
           return render(request,'register.html',{'form':form})
       
@login_required(login_url='login')
def product(request):
    products = Product.objects.filter(
        is_active=True
    )

    return render(request, 'product.html', {'products': products})

@login_required(login_url='login')
def add_product(request):
   add=ProductForm()
   if request.method=="GET":
      return render(request,'add_product.html',{'add':add})
   if request.method=="POST":
      add=ProductForm(request.POST)
      if add.is_valid():
         product=add.save(commit=False)
         product.user= request.user
         product.save()
         messages.success(request,'added sucessfully')
         return redirect('addproduct')
      else:
         return render(request,'add_product.html',{'add':add})

@login_required(login_url='login')
def update_product(request,product_id):
   post=get_object_or_404(Product,pk=product_id)
   if request.user !=post.user:
      return HttpResponseForbidden("you are not allowed to updated the post")
   form=ProductForm(instance=post)
   if request.method=='GET':
      return render(request,'update_product.html',{'form':form})
   if request.method=='POST':
      form=ProductForm(request.POST,instance=post)
      if form.is_valid():
         form.save()
         return redirect('product')
      else:
         return render(request,'update_product.html',{'form':form})

@login_required(login_url='login')
def delete_product(request, product_id):

    product = get_object_or_404(
        Product,
        id=product_id,
        user=request.user
    )
    product.is_active = False
    product.save()

    messages.success(request, "Product deleted successfully!")

    return redirect('product')

@login_required(login_url='login')
def user_sales(request):

    form = SalesForm()

    products = Product.objects.all()

    if request.method == "GET":
        return render(request, 'sales.html', {
            'form': form,
            'products': products
        })
    if request.method == "POST":

        form = SalesForm(request.POST)

        try:

            # 1. Validate customer and payment details
            if not form.is_valid():
                raise ValueError("Please check the customer and payment details.")

            # 2. Get cart data from HTML
            cart_items = json.loads(
                request.POST.get('cart_items', '[]')
            )

            if not isinstance(cart_items, list) or not cart_items:
                raise ValueError("Please add at least one product.")

            # 3. Combine duplicate product entries
            cart = {}

            for item in cart_items:

                product_id = int(item['product_id'])
                quantity = int(item['quantity'])

                if quantity <= 0:
                    raise ValueError("Invalid product quantity.")

                cart[product_id] = cart.get(product_id, 0) + quantity

            # 4. Start database transaction
            with transaction.atomic():

                # Lock selected product records
                selected_products = Product.objects.select_for_update().filter(
                    id__in=cart.keys()
                )

                product_dict = {
                    product.id: product
                    for product in selected_products
                }

                # Check whether all products exist
                if len(product_dict) != len(cart):
                    raise ValueError("One or more selected products were not found.")

                # 5. Calculate total and check stock
                grand_total = Decimal('0.00')

                for product_id, quantity in cart.items():

                    product = product_dict[product_id]

                    if quantity > product.quantity:
                        raise ValueError(
                            f"Insufficient stock for {product.product_name}. "
                            f"Available stock: {product.quantity}"
                        )

                    grand_total += product.price * quantity

                # 6. Generate invoice number
                invoice_number = (
                    'INV-' + uuid.uuid4().hex[:8].upper()
                )

                # 7. Create sales invoice
                sale = form.save(commit=False)

                sale.user = request.user
                sale.invoice_number = invoice_number
                sale.subtotal = grand_total
                sale.grand_total = grand_total

                sale.save()

                # 8. Create sales items and deduct stock
                for product_id, quantity in cart.items():

                    product = product_dict[product_id]

                    item_subtotal = product.price * quantity

                    SalesItem.objects.create(
                        sale=sale,
                        product=product,
                        quantity=quantity,
                        unit_price=product.price,
                        subtotal=item_subtotal
                    )

                    # Deduct purchased quantity
                    product.quantity -= quantity
                    product.save(update_fields=['quantity'])

            # 9. Redirect after successful transaction
            messages.success(request, "Invoice created successfully!")

            return redirect('sale_detail', sale_id=sale.id)

        except (ValueError, KeyError, TypeError, json.JSONDecodeError) as e:

            messages.error(request, str(e))

        # Display form again if validation fails
        return render(request, 'sales.html', {
            'form': form,
            'products': products
        })
    return redirect('sales')

@login_required(login_url='login')
def sale_detail(request, sale_id):

    # Get the particular invoice
    sale = get_object_or_404(
        Sales,
        id=sale_id,
        user=request.user
    )

    # Get all products belonging to this invoice
    sales_items = sale.items.select_related('product').all()

    return render(request, 'sale_detail.html', {
        'sale': sale,
        'sales_items': sales_items
    })

@login_required(login_url='login')
def sales_history(request):

    sales = Sales.objects.filter(
        user=request.user
    ).order_by('-sale_date')

    return render(request, 'sales_history.html', {
        'sales': sales
    })


@login_required(login_url='login')
def notifications(request):

    today = timezone.localdate()
    expiry_limit = today + timedelta(days=30)

    # Products that have already expired
    expired_products = Product.objects.filter(
        user=request.user,
        expiry_date__lt=today
    ).order_by('expiry_date')

    # Products expiring within the next 30 days
    expiring_products = Product.objects.filter(
        user=request.user,
        expiry_date__gte=today,
        expiry_date__lte=expiry_limit
    ).order_by('expiry_date')

    # Products whose stock is low
    low_stock_products = Product.objects.filter(
        user=request.user,
        quantity__lte=models.F('minimum_quantity')
    ).order_by('quantity')

    context = {
        'expired_products': expired_products,
        'expiring_products': expiring_products,
        'low_stock_products': low_stock_products,
    }

    return render(request, 'notifications.html', context)
