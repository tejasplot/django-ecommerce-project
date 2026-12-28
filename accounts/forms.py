from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.db import transaction
from .models import Customer


class CustomerRegistrationForm(UserCreationForm):

    first_name = forms.CharField(max_length=50)
    last_name = forms.CharField(max_length=50)
    email = forms.EmailField()
    phone_number = forms.CharField(max_length=15)

    class Meta:
        model = User
        fields = (
            'username',
            'first_name',
            'last_name',
            'email',
            'phone_number',
            'password1',
            'password2'
        )

    def clean_email(self):
        email = self.cleaned_data['email'].lower()

        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError(
                'This email already exists.'
            )

        return email

    @transaction.atomic
    def save(self, commit=True):
        user = super().save(commit=False)

        user.email = self.cleaned_data['email'].lower()

        if commit:
            user.save()

            Customer.objects.create(
                user=user,
                phone_number=self.cleaned_data['phone_number']
            )

        return user


class CustomerProfileForm(forms.ModelForm):

    first_name = forms.CharField(max_length=50)
    last_name = forms.CharField(max_length=50)

    class Meta:
        model = Customer
        fields = [
            'phone_number',
            'address_line',
            'city',
            'postal_code',
            'country'
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        if self.instance and self.instance.pk:
            self.fields['first_name'].initial = self.instance.user.first_name
            self.fields['last_name'].initial = self.instance.user.last_name

        self.order_fields([
            'first_name',
            'last_name',
            'phone_number',
            'address_line',
            'city',
            'postal_code',
            'country'
        ])

    def save(self, commit=True):
        customer = super().save(commit=False)

        customer.user.first_name = self.cleaned_data['first_name']
        customer.user.last_name = self.cleaned_data['last_name']

        if commit:
            customer.user.save()
            customer.save()

        return customer