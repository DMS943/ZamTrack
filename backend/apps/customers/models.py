"""
Customer models for ZamTrack.
"""
import uuid
from django.db import models
from django.core.validators import RegexValidator, EmailValidator
from django.utils import timezone


class Customer(models.Model):
    """
    Customer model representing businesses or individuals using ZamTrack services.
    
    Fields:
        id: UUID primary key
        name: Customer/business name
        email: Optional email address (unique if provided)
        phone_number: Zambian format phone number
        address: Physical address
        city: City in Zambia
        district: District in Zambia
        province: Province in Zambia
        business_registration_number: Optional registration number
        is_active: Whether customer is active
        created_at: Timestamp when customer was created
        updated_at: Last updated timestamp
    """
    
    # Zambian provinces
    PROVINCE_CHOICES = [
        ('central', 'Central Province'),
        ('copperbelt', 'Copperbelt Province'),
        ('eastern', 'Eastern Province'),
        ('luapula', 'Luapula Province'),
        ('lusaka', 'Lusaka Province'),
        ('muchinga', 'Muchinga Province'),
        ('northern', 'Northern Province'),
        ('northwestern', 'Northwestern Province'),
        ('southern', 'Southern Province'),
        ('western', 'Western Province'),
    ]
    
    # Zambian districts by province (expanded list)
    DISTRICT_CHOICES = [
        # Central Province
        ('kabwe', 'Kabwe'),
        ('kapiri_mposhi', 'Kapiri Mposhi'),
        ('mkushi', 'Mkushi'),
        ('serenje', 'Serenje'),
        # Copperbelt Province
        ('chingola', 'Chingola'),
        ('kitwe', 'Kitwe'),
        ('mufulira', 'Mufulira'),
        ('ndola', 'Ndola'),
        ('kalulushi', 'Kalulushi'),
        # Eastern Province
        ('chipata', 'Chipata'),
        ('katete', 'Katete'),
        ('lumazi', 'Lumazi'),
        # Luapula Province
        ('mansa', 'Mansa'),
        ('kawambwa', 'Kawambwa'),
        # Lusaka Province
        ('lusaka', 'Lusaka'),
        # Muchinga Province
        ('chinsali', 'Chinsali'),
        ('isoka', 'Isoka'),
        # Northern Province
        ('kasama', 'Kasama'),
        ('mbala', 'Mbala'),
        # Northwestern Province
        ('solwezi', 'Solwezi'),
        ('zambezi', 'Zambezi'),
        # Southern Province
        ('livingstone', 'Livingstone'),
        ('kazungula', 'Kazungula'),
        ('sinazongwe', 'Sinazongwe'),
        ('mazabuka', 'Mazabuka'),
        ('monze', 'Monze'),
        # Western Province
        ('kaoma', 'Kaoma'),
        ('limulunga', 'Limulunga'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(
        max_length=255,
        help_text='Customer or business name'
    )
    email = models.EmailField(
        unique=True,
        null=True,
        blank=True,
        validators=[EmailValidator()],
        help_text='Unique email address (optional)'
    )
    phone_number = models.CharField(
        max_length=20,
        validators=[
            RegexValidator(
                regex=r'^\+?260\d{9}$|^09\d{8}$',
                message='Please enter a valid Zambian phone number.',
                code='invalid_phone'
            )
        ],
        help_text='Zambian phone number format: +260978123456 or 0978123456'
    )
    address = models.CharField(
        max_length=255,
        blank=True,
        help_text='Street address'
    )
    city = models.CharField(
        max_length=100,
        blank=True,
        help_text='City name'
    )
    district = models.CharField(
        max_length=50,
        choices=DISTRICT_CHOICES,
        blank=True,
        help_text='Zambian district'
    )
    province = models.CharField(
        max_length=50,
        choices=PROVINCE_CHOICES,
        blank=True,
        help_text='Zambian province'
    )
    business_registration_number = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        unique=True,
        help_text='Optional business registration number'
    )
    is_active = models.BooleanField(
        default=True,
        help_text='Whether customer is active'
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text='Timestamp when customer was created'
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        help_text='Last updated timestamp'
    )
    
    class Meta:
        verbose_name = 'Customer'
        verbose_name_plural = 'Customers'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['email']),
            models.Index(fields=['phone_number']),
            models.Index(fields=['is_active']),
        ]
    
    def __str__(self):
        """Return customer name."""
        return self.name
    
    def clean(self):
        """Validate customer data."""
        from django.core.exceptions import ValidationError
        
        # Ensure email is unique if provided
        if self.email:
            existing = Customer.objects.filter(email=self.email).exclude(id=self.id).exists()
            if existing:
                raise ValidationError({'email': 'Email already in use.'})
    
    def get_shipment_count(self):
        """Get total number of shipments for this customer."""
        # Avoid circular import
        from apps.shipments.models import Shipment
        return Shipment.objects.filter(customer=self).count()
