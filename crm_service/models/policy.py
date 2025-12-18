
from django.db import models
from .customer import Customer
from .vehicle import Vehicle


class PolicyType(models.TextChoices):
    AUTO = "auto", "Auto Insurance"
    HOME = "home", "Home Insurance"
    LIFE = "life", "Life Insurance"
    HEALTH = "health", "Health Insurance"
    COMMERCIAL = "commercial", "Commercial Insurance"


class PolicyStatus(models.TextChoices):
    DRAFT = "draft", "Draft"
    ACTIVE = "active", "Active"
    EXPIRED = "expired", "Expired"
    CANCELLED = "cancelled", "Cancelled"
    PENDING = "pending", "Pending"


class Policy(models.Model):
        
    id = models.UUIDField(primary_key=True, editable=False)
    policy_number = models.CharField(max_length=50, unique=True)
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name="policies")
    vehicle = models.ForeignKey(
        Vehicle, on_delete=models.SET_NULL, null=True, blank=True, related_name="policies"
    )
    
    
    policy_type = models.CharField(max_length=20, choices=PolicyType.choices)
    status = models.CharField(
        max_length=20, choices=PolicyStatus.choices, default=PolicyStatus.DRAFT
    )
        
    coverage_amount = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    premium_amount = models.DecimalField(max_digits=10, decimal_places=2)
    deductible = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
        
    effective_date = models.DateField()
    expiration_date = models.DateField()
    renewal_date = models.DateField(null=True, blank=True)
        
    insurance_provider = models.CharField(max_length=255, blank=True)
    provider_policy_number = models.CharField(max_length=100, blank=True)
        
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
        
    notes = models.TextField(blank=True)
    
    class Meta:
        db_table = "policies"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["policy_number"]),
            models.Index(fields=["customer"]),
            models.Index(fields=["status"]),
            models.Index(fields=["expiration_date"]),
        ]
    
    def __str__(self):
        return f"{self.policy_number} - {self.customer} ({self.get_status_display()})"

