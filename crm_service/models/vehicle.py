
from django.db import models
from .customer import Customer


class Vehicle(models.Model):
        
    id = models.UUIDField(primary_key=True, editable=False)
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name="vehicles")
        
    make = models.CharField(max_length=50)
    model = models.CharField(max_length=50)
    year = models.IntegerField()
    vin = models.CharField(max_length=17, unique=True, blank=True)  # Vehicle Identification Number
    license_plate = models.CharField(max_length=20, blank=True)
    color = models.CharField(max_length=50, blank=True)
        
    vehicle_type = models.CharField(max_length=50, blank=True)  # e.g., "Sedan", "SUV", "Truck"
        
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = "vehicles"
        ordering = ["customer", "year", "make", "model"]
        indexes = [
            models.Index(fields=["customer"]),
            models.Index(fields=["vin"]),
        ]
    
    def __str__(self):
        return f"{self.year} {self.make} {self.model} ({self.vin or 'No VIN'})"

