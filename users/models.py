from django.conf import settings
from django.db import models

class Profile(models.Model):
    ROLE_CHOICES = (
        ('admin', 'Admin'),
        ('customer', 'Customer'),
        ('retailer', 'Retailer'),
        ('driver', 'Driver'),
    )

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='customer')
    photo = models.ImageField(upload_to='users/%Y/%m/%d', blank=True, null=True)
    address = models.CharField(max_length=255, blank=True, null=True)
    is_setup = models.BooleanField(default=False)

    def __str__(self):
        return f'{self.user.username} Profile'
    
    #Optional helper methods for role checks
    @property
    def is_admin(self):
        return self.role == 'admin'
    
    @property
    def is_customer(self):
        return self.role == 'customer'
    
    @property
    def is_retailer(self):
        return self.role == 'retailer'
    
    @property
    def is_driver(self):
        return self.role == 'driver'