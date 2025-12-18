
from django.db import models
from django.contrib.auth.models import User


class Agent(models.Model):
    """Represents an insurance agent"""
    
    id = models.UUIDField(primary_key=True, editable=False)
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="agent_profile")
        
    license_number = models.CharField(max_length=50, unique=True, blank=True)
    license_state = models.CharField(max_length=50, blank=True)
    license_expiration = models.DateField(null=True, blank=True)
        
    phone = models.CharField(max_length=20, blank=True)
    mobile = models.CharField(max_length=20, blank=True)
    
    
    total_sales = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    total_policies = models.IntegerField(default=0)
        
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = "agents"
        ordering = ["user__last_name", "user__first_name"]
    
    def __str__(self):
        return f"{self.user.get_full_name() or self.user.username}"

