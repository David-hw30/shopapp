from django.contrib.sitemaps import Sitemap
from .models import Product


class ShopSitemap(Sitemap):
    changefreq = "daily"
    priority = 0.7

    def items(self):
        return Product.objects.filter(archived=False).order_by("-id")

    def lastmod(self, obj: Product):
        return obj.created_at
