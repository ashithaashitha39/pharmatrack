from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.db.models import Q, Sum
from .models import *
from .models import MedicalStore
from django.utils import timezone
from datetime import timedelta, datetime
from django.contrib import messages
from django import forms


# ----------------------
# SMART STOCK FUNCTION (FIFO LOGIC)
# ----------------------
def update_stock(medicine, qty, flow_type):
    batches = Batch.objects.filter(medicine=medicine).order_by("id")

    if not batches.exists() or qty <= 0:
        return False

    if flow_type == "IN":
        batch = batches.last()
        batch.stock += qty
        batch.save()
        return True

    elif flow_type == "OUT":
        remaining = qty

        for batch in batches:
            if batch.stock >= remaining:
                batch.stock -= remaining
                batch.save()
                return True
            else:
                remaining -= batch.stock
                batch.stock = 0
                batch.save()

        return False


# ----------------------
# HOME
# ----------------------
def home(request):
    return render(request, 'main/home.html')


def about(request):
    return render(request, 'main/about.html')


def login_view(request):
    if request.method == "POST":
        return redirect('/dashboard/')
    return render(request, 'main/login.html')


def dashboard(request):
    return render(request, 'main/dashboard.html')


# ----------------------
# PHARMAVAULT (UPDATED WITH ALERTS)
# ----------------------
def pharmavault(request):
    medicines = Medicine.objects.all()
    batches = Batch.objects.select_related('medicine').all()

    total_medicines = medicines.count()
    total_batches = batches.count()

    # LOW STOCK
    low_stock_list = Batch.objects.filter(stock__lt=10).select_related("medicine")
    low_stock = low_stock_list.count()

    # EXPIRY
    today = timezone.now().date()
    upcoming = today + timedelta(days=30)

    expiring_list = []

    for b in batches:
        try:
            exp_date = datetime.strptime(b.expiry, "%Y-%m").date()
            if today <= exp_date <= upcoming:
                expiring_list.append(b)
        except:
            continue

    expiring = len(expiring_list)

    # ALERT SYSTEM
    alerts = []

    for item in low_stock_list:
        alerts.append(f"⚠️ LOW STOCK: {item.medicine.name} ({item.stock} left)")

    for item in expiring_list:
        alerts.append(f"⏳ EXPIRING: {item.medicine.name} (Batch {item.batch_number})")

    return render(request, "main/pharmavault.html", {
        "medicines": medicines,
        "batches": batches,

        "total_medicines": total_medicines,
        "total_batches": total_batches,

        "low_stock": low_stock,
        "expiring": expiring,

        "low_stock_list": low_stock_list,
        "expiring_list": expiring_list,

        "alerts": alerts,
    })


# ----------------------
# ADD MEDICINE
# ----------------------
def add_medicine(request):
    if request.method == "POST":
        name = request.POST.get("name", "").strip()

        if not name:
            messages.error(request, "Medicine name required")
        elif Medicine.objects.filter(name__iexact=name).exists():
            messages.warning(request, "Medicine already exists")
        else:
            Medicine.objects.create(name=name)
            messages.success(request, "Medicine added")

        return redirect("pharmavault")

    return redirect("pharmavault")


# ----------------------
# ADD BATCH
# ----------------------
def add_batch(request):
    if request.method == "POST":
        medicine_id = request.POST.get("medicine")
        batch_number = request.POST.get("batch_number", "").strip()
        stock = int(request.POST.get("stock") or 0)
        expiry = request.POST.get("expiry")

        medicine = get_object_or_404(Medicine, id=medicine_id)

        if Batch.objects.filter(medicine=medicine, batch_number=batch_number).exists():
            messages.error(request, "Batch already exists")
        else:
            Batch.objects.create(
                medicine=medicine,
                batch_number=batch_number,
                stock=stock,
                expiry=expiry
            )
            messages.success(request, "Batch added")

        return redirect("pharmavault")

    return redirect("pharmavault")


# ----------------------
# AJAX SEARCH
# ----------------------
def ajax_search_medicine(request):
    q = request.GET.get("q", "")

    results = Batch.objects.filter(
        Q(medicine__name__icontains=q) |
        Q(batch_number__icontains=q)
    ).select_related("medicine")

    data = [{
        "name": b.medicine.name,
        "batch_number": b.batch_number,
        "stock": b.stock,
        "expiry": b.expiry,
    } for b in results]

    return JsonResponse({"data": data})


# ----------------------
# STOCK TRANSFER
# ----------------------
class TransferStockForm(forms.ModelForm):
    class Meta:
        model = StockMovement
        fields = ['medicine', 'quantity', 'from_location', 'to_location', 'reason']


def transfer_stock(request):
    form = TransferStockForm(request.POST or None)

    if request.method == 'POST' and form.is_valid():
        transfer = form.save(commit=False)
        transfer.movement_type = 'TRANSFER'
        transfer.save()
        messages.success(request, "Stock transferred successfully!")
        return redirect('transfer_stock')

    return render(request, 'main/transfer_stock.html', {'form': form})


# ----------------------
# STOCKFLOW DASHBOARD
# ----------------------
def stockflow_main(request):
    return render(request, "main/stockflow_main.html", {
        "medicines": Medicine.objects.all(),
        "total_batches": Batch.objects.count(),
        "stock_in_qty": StockFlow.objects.filter(flow_type="IN").aggregate(total=Sum('qty'))['total'] or 0,
        "stock_out_qty": StockFlow.objects.filter(flow_type="OUT").aggregate(total=Sum('qty'))['total'] or 0,
    })


# ----------------------
# STOCK IN
# ----------------------
def stock_in(request):
    medicines = Medicine.objects.all()
    suppliers = Supplier.objects.all()

    if request.method == "POST":
        medicine = get_object_or_404(Medicine, id=request.POST.get("medicine"))
        qty = int(request.POST.get("qty") or 0)

        supplier_id = request.POST.get("supplier")

        if not supplier_id:
            messages.error(request, "Please select supplier")
            return redirect("stock_in")

        supplier = get_object_or_404(Supplier, id=supplier_id)

        update_stock(medicine, qty, "IN")

        StockFlow.objects.create(
            medicine=medicine,
            qty=qty,
            flow_type="IN",
            receiver=supplier.name,
            date=request.POST.get("date"),
            notes=request.POST.get("notes"),
        )

        messages.success(request, "Stock Added")
        return redirect("stock_in")

    return render(request, "main/stock_in.html", {
        "medicines": medicines,
        "suppliers": suppliers
    })


# ----------------------
# STOCK OUT
# ----------------------
def stock_out(request):
    medicines = Medicine.objects.all()

    if request.method == "POST":
        medicine = get_object_or_404(Medicine, id=request.POST.get("medicine"))
        qty = int(request.POST.get("qty") or 0)

        if not update_stock(medicine, qty, "OUT"):
            messages.error(request, "Not enough stock!")
            return redirect("stock_out")

        messages.success(request, "Stock Removed")
        return redirect("stock_out")

    return render(request, "main/stock_out.html", {"medicines": medicines})


# ----------------------
# STOCK HISTORY
# ----------------------
def stock_history(request):
    records = StockFlow.objects.select_related("medicine").order_by("-date")

    return render(request, "main/stock_history.html", {
        "records": records
    })


# ----------------------
# SUPPLY HUB
# ----------------------
def supplyhub(request):
    return render(request, "main/supplyhub.html")


# ----------------------
# SUPPLIERS
# ----------------------
def suppliers(request):
    if request.method == "POST":
        Supplier.objects.create(
            name=request.POST.get("name"),
            contact_person=request.POST.get("contact_person"),
            phone=request.POST.get("phone"),
            email=request.POST.get("email"),
            address=request.POST.get("address"),
        )
        messages.success(request, "Supplier added successfully")
        return redirect("suppliers")

    return render(request, "main/suppliers.html", {
        "suppliers": Supplier.objects.all().order_by("-id")
    })


# ----------------------
# PURCHASE ORDERS
# ----------------------
def purchase_orders(request):
    if request.method == "POST":
        PurchaseOrder.objects.create(
            supplier_id=request.POST.get("supplier"),
            medicine_id=request.POST.get("medicine"),
            quantity=request.POST.get("quantity"),
            expected_date=request.POST.get("delivery_date"),
        )
        messages.success(request, "Order Created")
        return redirect("purchase_orders")

    return render(request, "main/purchase_orders.html", {
        "orders": PurchaseOrder.objects.select_related("supplier", "medicine"),
        "suppliers": Supplier.objects.all(),
        "medicines": Medicine.objects.all(),
    })


def update_po_status(request, po_id):
    po = get_object_or_404(PurchaseOrder, id=po_id)

    if request.method == "POST":
        new_status = request.POST.get("status")
        if new_status == "RECEIVED" and po.status != "RECEIVED":
            po.status = new_status
            po.save()
            update_stock(po.medicine, po.quantity, "IN")

    return redirect("purchase_orders")

def medical_stores(request):
    if request.method=="POST":
        name=request.POST.get("name")
        owner=request.POST.get("owner_name")
        phone=request.POST.get("phone")
        address=request.POST.get("address")
        MedicalStore.objects.create(
            name=name,
            owner_name=owner,
            phone=phone,
            address=address
            )
        return redirect("stores")
    stores=MedicalStore.objects.all()
    return render(request,"main/stores.html",{
                      "stores":stores
                     })
      
# ----------------------
# DISTRIBUTION
# ----------------------
def distribution(request):
    medicines = Medicine.objects.all()
    stores = MedicalStore.objects.all()

    if request.method == "POST":
        medicine = get_object_or_404(Medicine, id=request.POST.get("medicine"))
        store=get_object_or_404(MedicalStore,id=request.POST.get("medical_store"))
        qty = int(request.POST.get("quantity") or 0)
        if not update_stock(medicine, qty, "OUT"):
            messages.error(request, "Not enough stock!")
            return redirect("distribution")

        Distribution.objects.create(
            medicine=medicine,
            medical_store=store,
            distribution_type=request.POST.get("distribution_type"),
            quantity=qty,
            address=request.POST.get("address"),
        )

        StockFlow.objects.create(
            medicine=medicine,
            qty=qty,
            flow_type="OUT",
            date=request.POST.get("date") or timezone.now().date(),
            notes="Distributed to medical store"
        )

        messages.success(request, "Distributed")
        return redirect("distribution")

    return render(request, "main/distribution.html"), {
        "medicines":medicines,
        "stores":stores,
        "distributions": Distribution.objects.select_related("medicine","medical_store")
    }


# ----------------------
# INSIGHTS
# ----------------------
def insights_dashboard(request):
    return render(request, "main/insightreports.html")


def pharmavalut_data(request):
    total = Medicine.objects.count()
    low = Batch.objects.filter(stock__lt=10).count()

    return JsonResponse({
        "module_name": "PharmaVault",
        "charts": [{
            "type": "bar",
            "data": {
                "labels": ["Total", "Low Stock"],
                "datasets": [{"data": [total, low]}]
            }
        }]
    })


def stockflow_data(request):
    stock_in = StockFlow.objects.filter(flow_type="IN").aggregate(total=Sum('qty'))['total'] or 0
    stock_out = StockFlow.objects.filter(flow_type="OUT").aggregate(total=Sum('qty'))['total'] or 0

    return JsonResponse({
        "module_name": "StockFlow",
        "charts": [{
            "type": "doughnut",
            "data": {
                "labels": ["IN", "OUT"],
                "datasets": [{"data": [stock_in, stock_out]}]
            }
        }]
    })


def supplyhub_data(request):
    return JsonResponse({
        "module_name": "SupplyHub",
        "charts": [{
            "type": "bar",
            "data": {
                "labels": ["Suppliers"],
                "datasets": [{"data": [Supplier.objects.count()]}]
            }
        }]
    })