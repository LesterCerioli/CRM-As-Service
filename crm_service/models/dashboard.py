"""
Dashboard configuration models
"""
from django.db import models
from django.contrib.auth.models import User


class Dashboard(models.Model):
        
    id = models.UUIDField(primary_key=True, editable=False)
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)
        
    created_by = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="created_dashboards"
    )
        
    is_public = models.BooleanField(default=False)
    shared_with = models.ManyToManyField(User, blank=True, related_name="shared_dashboards")
        
    layout_config = models.JSONField(default=dict, blank=True)
        
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = "dashboards"
        ordering = ["-created_at"]
    
    def __str__(self):
        return self.name


class WidgetType(models.TextChoices):
    CHART = "chart", "Chart"
    TABLE = "table", "Table"
    METRIC = "metric", "Metric"
    LIST = "list", "List"
    CUSTOM = "custom", "Custom"


class DashboardWidget(models.Model):
        
    id = models.UUIDField(primary_key=True, editable=False)
    dashboard = models.ForeignKey(
        Dashboard, on_delete=models.CASCADE, related_name="widgets"
    )
        
    widget_type = models.CharField(max_length=20, choices=WidgetType.choices)
    title = models.CharField(max_length=255)
    position_x = models.IntegerField(default=0)
    position_y = models.IntegerField(default=0)
    width = models.IntegerField(default=4)
    height = models.IntegerField(default=3)
        
    data_source = models.JSONField(default=dict, blank=True)
        
    widget_config = models.JSONField(default=dict, blank=True)
        
    is_visible = models.BooleanField(default=True)
    
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = "dashboard_widgets"
        ordering = ["position_y", "position_x"]
    
    def __str__(self):
        return f"{self.title} ({self.dashboard.name})"


class WidgetConfiguration(models.Model):
    
    
    id = models.UUIDField(primary_key=True, editable=False)
    name = models.CharField(max_length=255)
    widget_type = models.CharField(max_length=20, choices=WidgetType.choices)
        
    configuration = models.JSONField(default=dict)
        
    is_public = models.BooleanField(default=False)
    created_by = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="created_widget_configs"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = "widget_configurations"
        ordering = ["name"]
    
    def __str__(self):
        return f"{self.name} ({self.get_widget_type_display()})"

