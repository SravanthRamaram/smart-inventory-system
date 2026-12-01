from django.contrib.auth.models import User # type: ignore
from django.contrib.auth.forms import UserCreationForm
from django.forms import ModelForm
from django import forms
from .models import Product,Sales

class RegistrationForm(UserCreationForm):
    class Meta:
        model=User
        fields=['username','email','password1','password2']

class ProductForm(ModelForm):
    class Meta:
        model=Product
        fields=['product_name','category','price','quantity','minimum_quantity','expiry_date']

class SalesForm(forms.ModelForm):

    class Meta:
        model = Sales

        fields = [
            'customer_name',
            'phone',
            'email',
            'payment_method',
            'amount_tendered'
        ]

        widgets = {

            'customer_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter customer name'
            }),

            'phone': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter phone number'
            }),

            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter email address'
            }),

            'amount_tendered': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter amount tendered',
                'step': '0.01',
                'min': '0'
            }),
        }

    payment_method = forms.ChoiceField(
        choices=[
            ('', 'Select Payment Method'),
            ('Cash', 'Cash'),
            ('UPI', 'UPI'),
            ('Card', 'Card'),
        ],
        widget=forms.Select(attrs={
            'class': 'form-select'
        })
    )


