import csv
import io
from django.contrib.auth import get_user_model
from django.contrib import admin
from django.db.models import QuerySet
from django.http import HttpRequest
from django.urls import path
from django.shortcuts import redirect, render
from .models import Product, Order
from .admin_mixins import ExportAsCSVMixin
from .forms import CSVImportForm

User = get_user_model()


class OrderInline(admin.TabularInline):
    model = Product.orders.through


@admin.action(description="Archive products")
def mark_archived(modeladmin: admin.ModelAdmin, request: HttpRequest, queryset: QuerySet):
    queryset.update(archived=True)


@admin.action(description="Unarchive products")
def mark_unarchived(modeladmin: admin.ModelAdmin, request: HttpRequest, queryset: QuerySet):
    queryset.update(archived=False)


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin, ExportAsCSVMixin):
    actions = [
        mark_archived,
        mark_unarchived,
        "export_csv"
    ]
    inlines = [
        OrderInline,
    ]

    list_display = "pk", "name", "description_short", "price", "discount", "archived"
    list_display_links = "pk", "name"
    ordering = "-name", "pk"
    search_fields = "name", "description"

    fieldsets = [
        (None, {
            "fields": ("name", "description"),
        }),
        ("Price options", {
            "fields": ("price", "discount"),
            "classes": ("wide", "collapse"),
        }),
        ("Extra options", {
            "fields": ("archived",),
            "classes": ("collapse",),
            "description": "Extra options. Field 'archived' is for soft delete",
        })
    ]

    def description_short(self, obj: Product) -> str:
        if len(obj.description) < 48:
            return obj.description
        return obj.description[:48] + "..."


class ProductInline(admin.StackedInline):
    model = Order.products.through


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    change_list_template = "shopapp/orders-changelist.html"
    inlines = [
        ProductInline,
    ]

    list_display = (
        "delivery_address",
        "promocode",
        "created_at",
        "user_verbose",
    )

    def get_queryset(self, request):
        return Order.objects.select_related("user").prefetch_related("products")

    def user_verbose(self, obj: Order) -> str:
        return obj.user.first_name or obj.user.username

    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path(
                "import-csv/",
                self.admin_site.admin_view(self.import_csv),
                name="shopapp_order_import_csv",
            ),
        ]
        return custom_urls + urls

    def import_csv(self, request: HttpRequest):
        if request.method == "POST":
            form = CSVImportForm(request.POST, request.FILES)
            if form.is_valid():
                csv_file = form.cleaned_data["csv_file"]
                decoded_file = csv_file.read().decode("utf-8-sig")
                reader = csv.DictReader(io.StringIO(decoded_file))

                for row in reader:
                    user = User.objects.get(pk=int(row["user_id"]))
                    order = Order.objects.create(
                        delivery_address=row.get("delivery_address", "").strip(),
                        promocode=row.get("promocode", "").strip(),
                        user=user,
                    )
                    raw_product_ids = [
                        pid.strip()
                        for pid in row.get("product_ids", "").split(";")
                        if pid.strip()
                    ]
                    if raw_product_ids:
                        products = Product.objects.filter(
                            pk__in=[int(pid) for pid in raw_product_ids]
                        )
                        order.products.set(products)

                self.message_user(request, "Заказы успешно импортированы")
                return redirect("admin:shopapp_order_changelist")
        else:
            form = CSVImportForm()

        context = {
            "form": form,
            "opts": self.model._meta,
        }
        return render(request, "admin/csv-form.html", context)
