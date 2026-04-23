from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


# -----------------------------
# MEDICINE
# -----------------------------
class Medicine(models.Model):
    name = models.CharField(max_length=200)

    def __str__(self):
        return self.name


# -----------------------------
# BATCH MANAGEMENT (CORE STOCK)
# -----------------------------
class Batch(models.Model):
    medicine = models.ForeignKey(Medicine, on_delete=models.CASCADE, related_name="batches")
    batch_number = models.CharField(max_length=100)
    stock = models.IntegerField()
    expiry = models.CharField(max_length=7)  # MM/YYYY

    class Meta:
        unique_together = ('medicine', 'batch_number')

    def __str__(self):
        return f"{self.medicine.name} - {self.batch_number}"


# -----------------------------
# STOCK LOCATION
# -----------------------------
class StockLocation(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True, null=True)

    def __str__(self):
        return self.name


# -----------------------------
# STOCK MOVEMENT (ADVANCED TRACKING)
# -----------------------------
class StockMovement(models.Model):
    MOVEMENT_TYPES = [
        ('IN', 'In'),
        ('OUT', 'Out'),
        ('TRANSFER', 'Transfer'),
    ]

    medicine = models.ForeignKey(Medicine, on_delete=models.CASCADE)
    movement_type = models.CharField(max_length=10, choices=MOVEMENT_TYPES)
    quantity = models.IntegerField()

    from_location = models.ForeignKey(
        StockLocation, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='from_transfers'
    )

    to_location = models.ForeignKey(
        StockLocation, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='to_transfers'
    )

    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    reason = models.TextField(blank=True, null=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.medicine.name} | {self.movement_type} | {self.quantity}"


# -----------------------------
# SUPPLIER
# -----------------------------
class Supplier(models.Model):
    name = models.CharField(max_length=200)
    contact_person = models.CharField(max_length=150, blank=True)
    phone = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)
    address = models.TextField(blank=True)
    added_on = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return self.name


# -----------------------------
# STOCK FLOW (CONNECTED TO SUPPLIER)
# -----------------------------
class StockFlow(models.Model):
    TYPE_CHOICES = (
        ("IN", "Stock In"),
        ("OUT", "Stock Out"),
    )

    medicine = models.ForeignKey(Medicine, on_delete=models.CASCADE)
    qty = models.PositiveIntegerField()
    flow_type = models.CharField(max_length=3, choices=TYPE_CHOICES)

    # ✅ Connected Supplier (for Stock IN)
    supplier = models.ForeignKey(
        Supplier,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    # ✅ Receiver (for Stock OUT)
    receiver = models.CharField(max_length=200, blank=True)

    date = models.DateField()
    notes = models.TextField(blank=True)

    def __str__(self):
        if self.flow_type == "IN":
            return f"{self.medicine.name} IN from {self.supplier}"
        return f"{self.medicine.name} OUT to {self.receiver}"


# -----------------------------
# PURCHASE ORDER
# -----------------------------
class PurchaseOrder(models.Model):
    ORDER_STATUS = [
        ('PENDING', 'Pending'),
        ('APPROVED', 'Approved'),
        ('RECEIVED', 'Received'),
        ('CANCELLED', 'Cancelled'),
    ]

    supplier = models.ForeignKey(Supplier, on_delete=models.CASCADE)
    medicine = models.ForeignKey(Medicine, on_delete=models.CASCADE)

    quantity = models.PositiveIntegerField()

    order_date = models.DateField(default=timezone.now)
    expected_date = models.DateField(blank=True, null=True)

    status = models.CharField(max_length=20, choices=ORDER_STATUS, default='PENDING')
    notes = models.TextField(blank=True)

    def __str__(self):
        return f"PO-{self.id} | {self.supplier.name}"

class MedicalStore(models.Model):
    name=models.CharField(max_length=200)
    def __str__(self):
        return self.name
# -----------------------------
# DISTRIBUTION
# -----------------------------
class Distribution(models.Model):
    DISTRIBUTION_TYPE = [
        ('HOSPITAL', 'Hospital'),
        ('CLINIC', 'Clinic'),
        ('PHARMACY', 'Pharmacy'),
        ('OTHER', 'Other')
    ]

    medicine = models.ForeignKey(Medicine, on_delete=models.CASCADE)

class MedicalStore(models.Model):
    name=models.CharField(max_length=150)
    owner_name=models.CharField(max_length=100,blank=True)
    phone=models.CharField(max_length=15,blank=True)
    email=models.EmailField(blank=True)
    address=models.TextField(blank=True)
    created_at=models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name