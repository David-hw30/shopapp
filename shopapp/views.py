from timeit import default_timer
from django.contrib.auth import get_user_model
from django.http import HttpResponse, HttpRequest, HttpResponseRedirect, JsonResponse
from django.core.files.storage import FileSystemStorage
from django.shortcuts import render
from django.urls import reverse_lazy, reverse
from shopapp.forms import ProductForm, OrderForm
from shopapp.models import Product, Order
from django.core.cache import cache
from django.shortcuts import get_object_or_404
from django.contrib.auth.decorators import user_passes_test
from .serializers import ProductSerializer, OrderSerializer
from rest_framework.viewsets import ModelViewSet
from django.contrib.syndication.views import Feed
from rest_framework.filters import SearchFilter, OrderingFilter
from django_filters.rest_framework import DjangoFilterBackend
from django.contrib.auth.mixins import (PermissionRequiredMixin,
                                        LoginRequiredMixin,
                                        UserPassesTestMixin,
                                        )
from django.views.generic import (TemplateView,
                                  ListView,
                                  DetailView,
                                  CreateView,
                                  UpdateView,
                                  DeleteView,
                                  )

User = get_user_model()


class ShopIndexView(TemplateView):

    def get(self, request, **kwargs):
        products = [
            ('Laptop', 1999),
            ('Desktop', 2999),
            ('Smartphone', 999)
        ]
        context = {
            'products': products,
            'time_running': default_timer(),
        }

        return render(request, 'shopapp/shop-index.html', context=context)


class ProductsListView(ListView):
    model = Product
    template_name = "shopapp/products-list.html"
    context_object_name = "products"

    def get_queryset(self):
        return Product.objects.filter(archived=False)


class ProductDetailView(DetailView):
    model = Product
    template_name = "shopapp/product-details.html"
    context_object_name = "product"


class ProductCreateView(PermissionRequiredMixin, CreateView):
    model = Product
    form_class = ProductForm
    template_name = "shopapp/create-product.html"
    success_url = reverse_lazy("shopapp:products_list")
    permission_required = "shopapp.add_product"

    def form_valid(self, form):
        form.instance.created_by = self.request.user
        return super().form_valid(form)


class ProductUpdateView(LoginRequiredMixin,
                        UpdateView,
                        UserPassesTestMixin):
    model = Product
    form_class = ProductForm
    template_name = "shopapp/update-product.html"

    def test_func(self):
        product = self.get_object()
        user = self.request.user
        if user.is_superuser:
            return True

        return (user.has_perm("shopapp.change_product")
                and product.created_by == user)

    def get_success_url(self):
        return reverse_lazy(
            "shopapp:product_detail",
            kwargs={"pk": self.object.pk}
        )


class ProductArchiveView(DeleteView):
    model = Product
    template_name = "shopapp/product-archive-confirm.html"
    success_url = reverse_lazy("shopapp:products_list")

    def form_valid(self, form):
        self.object = self.get_object()
        self.object.archived = True
        self.object.save()

        return HttpResponseRedirect(self.get_success_url())


def handle_file_upload(request: HttpRequest) -> HttpResponse:
    if request.method == "POST" and request.FILES.get("myfile"):
        max_size = 5 * 1024 * 1024
        myfile = request.FILES["myfile"]
        if myfile.size > max_size:
            return HttpResponse('The file is too large. The maximum size is 5 MB.',
                                status=429)

        fs = FileSystemStorage()
        filename = fs.save(myfile.name, myfile)

        print("saved file", filename)

    return render(
        request,
        "shopapp/file-upload.html"
    )


class OrdersListView(ListView):
    model = Order
    template_name = "shopapp/orders-list.html"
    context_object_name = "orders"


class OrderDetailView(DetailView):
    model = Order
    template_name = "shopapp/order-details.html"
    context_object_name = "order"
    permission_required = "shopapp.view_order"


class OrderCreateView(CreateView):
    model = Order
    form_class = OrderForm
    template_name = "shopapp/create-order.html"
    success_url = reverse_lazy("shopapp:orders_list")


class OrderUpdateView(UpdateView):
    model = Order
    form_class = OrderForm
    template_name = "shopapp/update-order.html"
    success_url = reverse_lazy("shopapp:orders_list")


class OrderDeleteView(DeleteView):
    model = Order
    template_name = "shopapp/order-delete-confirm.html"
    success_url = reverse_lazy("shopapp:orders_list")


@user_passes_test(lambda user: user.is_staff)
def orders_export(request):
    orders = Order.objects.select_related('user'
                                          ).prefetch_related('products')

    orders_data = []

    for order in orders:
        orders_data.append({
            'id': order.id,
            'delivery_address': order.delivery_address,
            'promocode': order.promocode,
            'user_id': order.user_id,
            'product_ids': [
                product.id for product in order.products.all()
            ],
        })

    return JsonResponse({'orders': orders_data})


class ProductViewSet(ModelViewSet):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer

    filter_backends = [
        SearchFilter,
        OrderingFilter,
    ]

    search_fields = [
        'name',
        'description',
    ]

    ordering_fields = [
        'name',
        'price',
        'discount',
        'created_at',
    ]

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


class OrderViewSet(ModelViewSet):
    queryset = Order.objects.all()
    serializer_class = OrderSerializer

    filter_backends = [
        DjangoFilterBackend,
        OrderingFilter,
    ]

    filterset_fields = [
        'user',
        'promocode',
        'created_at',
    ]

    ordering_fields = [
        'created_at',
        'delivery_address',
        'promocode',
    ]


class LatestProductsFeed(Feed):
    title = "Последние товары магазина"
    link = "/shop/products/latest/feed/"
    description = "Обновления и последние добавленные товары"

    def items(self):
        return Product.objects.filter(archived=False).order_by("-created_at")[:10]

    def item_title(self, item: Product):
        return item.name

    def item_description(self, item: Product):
        return item.description

    def item_link(self, item: Product):
        return reverse("shopapp:product_detail", kwargs={"pk": item.pk})


class UserOrdersListView(LoginRequiredMixin, ListView):
    model = Order
    template_name = "shopapp/user-orders-list.html"
    context_object_name = "orders"

    def get_queryset(self):
        user_id = self.kwargs["user_id"]
        self.owner = get_object_or_404(User, pk=user_id)
        return (
            Order.objects.filter(user=self.owner)
            .select_related("user")
            .prefetch_related("products")
            .order_by("pk")
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["owner"] = self.owner
        return context


def user_orders_export(request: HttpRequest, user_id: int) -> JsonResponse:
    owner = get_object_or_404(User, pk=user_id)
    cache_key = f"user_{owner.pk}_orders_export"
    cached_orders = cache.get(cache_key)

    if cached_orders is not None:
        return JsonResponse({"orders": cached_orders}, json_dumps_params={"ensure_ascii": False})

    orders_qs = (
        Order.objects.filter(user=owner)
        .prefetch_related("products")
        .order_by("pk")
    )

    serialized_orders = [
        {
            "id": order.pk,
            "delivery_address": order.delivery_address,
            "promocode": order.promocode,
            "created_at": order.created_at.isoformat(),
            "user_id": order.user_id,
            "products": [
                {
                    "id": product.pk,
                    "name": product.name,
                    "price": str(product.price),
                }
                for product in order.products.all()
            ],
        }
        for order in orders_qs
    ]

    cache.set(cache_key, serialized_orders)
    return JsonResponse({"orders": serialized_orders}, json_dumps_params={"ensure_ascii": False})
