from django.db import models

class Register(models.Model):
    GENDER_CHOICES = [
        ('M', 'Male'),
        ('F', 'Female'),
        ('O', 'Other'),
    ]

    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    contact = models.CharField(max_length=15)
    age = models.IntegerField()
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES)
    address = models.TextField()
    password=models.IntegerField()

    def __str__(self):
        return self.name
    
class Product(models.Model):

    STATUS_CHOICES = [
        ('active', 'Active'),
        ('inactive', 'Inactive'),
    ]    
    product_name=models.CharField(max_length=20)
    price=models.IntegerField()
    category=models.CharField(max_length=50)
    brand=models.CharField(max_length=50)
    product_img=models.ImageField()
    stock=models.CharField(max_length=50)
    description=models.CharField(max_length=200)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES)
    def __str__(self):
        return self.name
    
class Order_user(models.Model):

    name = models.CharField(max_length=100)
    email = models.EmailField()
    contact = models.CharField(max_length=15)

    address = models.TextField()
    city = models.CharField(max_length=50)
    pincode = models.CharField(max_length=10)

    quantity = models.CharField(default=1)

    PAYMENT_CHOICES = [
        ('online', 'Online Payment'),
        ('cod', 'Cash on Delivery'),
    ]

    payment = models.CharField(max_length=10, choices=PAYMENT_CHOICES)

    # Razorpay fields
    order_id = models.CharField(max_length=200, blank=True, null=True)
    payment_id = models.CharField(max_length=200, blank=True, null=True)

    # Product info (optional but useful)
    product_name = models.CharField(max_length=200)
    amount = models.IntegerField()

    # Status
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('paid', 'Paid'),
        ('failed', 'Failed'),
    ]

    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')

    # Date
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name
    
class Oreder_History(models.Model):
    order_id = models.CharField(max_length=50)
    amount= models.IntegerField()
    razorpay_transaction_id = models.CharField(max_length=100,blank=True)
    payment_status = models.BooleanField(default=False) 
    