"""
Django models for CRM entities
"""
from .tenant import Tenant
from .customer import Customer
from .lead import Lead
from .vehicle import Vehicle
from .policy import Policy, PolicyType
from .agent import Agent
from .dashboard import Dashboard, DashboardWidget, WidgetConfiguration

__all__ = [
    "Tenant",
    "Customer",
    "Lead",
    "Vehicle",
    "Policy",
    "PolicyType",
    "Agent",
    "Dashboard",
    "DashboardWidget",
    "WidgetConfiguration",
]

