from django.contrib import admin
from .models import Product

class ProductAdmin(admin.ModelAdmin):
    list_display=['user','product_name','category','price','quantity','minimum_quantity','expiry_date','created_at']

admin.site.register(Product,ProductAdmin)

