"""
URL configuration for inventory project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from dhanda import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('',views.home,name='home'),
    path('login/',views.user_login,name='login'),
    path('register/',views.user_register,name='register'),
     path('sales/',views.user_sales,name='sales'),
     path('logout/',views.user_logout,name='logout'),
     path('product/',views.product,name='product'),
    path('addproduct/',views.add_product,name='addproduct'),
    path('updateproduct/<int:product_id>/',views.update_product,name='edit'),
    path('deleteproduct/<int:product_id>/',views.delete_product,name='delete'),
    path('sale/',views.user_sales,name='sale'),
    path(
    'sale-detail/<int:sale_id>/',
    views.sale_detail,
    name='sale_detail'
),
path('sales-history/', views.sales_history, name='sales_history'),
path('notifications/', views.notifications, name='notifications'),
    # path('sales-list/',views.sales_list,name='sales_list'),
    # path('sale-detail/<int:sale_id>/',views.sale_detail,name='sale_detail'),


]


