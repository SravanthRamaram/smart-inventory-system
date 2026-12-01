from django.db import models
from django.contrib.auth.models import User
# Create your models here.
class Product(models.Model):
    user=models.ForeignKey(User, on_delete=models.CASCADE)
    product_name=models.CharField(max_length=100)
    category=models.CharField(max_length=100)
    price=models.DecimalField(max_digits=10,decimal_places=2)
    quantity=models.PositiveIntegerField()
    minimum_quantity=models.PositiveIntegerField(default=5)
    expiry_date=models.DateField(null=True,blank=True)
    created_at=models.DateField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

def __str__(self):
        return self.product_name

class Sales(models.Model):
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE
    )

    invoice_number = models.CharField(
        max_length=30,
        unique=True
    )

    customer_name = models.CharField(
        max_length=100,
        blank=True
    )

    phone = models.CharField(
        max_length=15,
        blank=True
    )

    email = models.EmailField(
        blank=True
    )

    sale_date = models.DateTimeField(auto_now_add=True)

    subtotal = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0
    )

    grand_total = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0
    )

    payment_method = models.CharField(
        max_length=20
    )

    amount_tendered = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0
    )

    def __str__(self):
        return self.invoice_number
    

class SalesItem(models.Model):

    sale = models.ForeignKey(
        Sales,
        on_delete=models.CASCADE,
        related_name='items'
    )

    product = models.ForeignKey(
        Product,
        on_delete=models.PROTECT
    )

    quantity = models.PositiveIntegerField()

    unit_price = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    subtotal = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    def __str__(self):
        return self.product.product_name
