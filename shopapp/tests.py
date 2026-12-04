from django.test import TestCase
from django.contrib.auth.models import User, Permission
from django.urls import reverse
from shopapp.models import Order


class OrderDetailViewTestCase(TestCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()

        cls.user = User.objects.create_user(
            username='test_user',
            password='test_password'
        )

        permission = Permission.objects.get(
            content_type__app_label='shopapp',
            codename='view_order'
        )

        cls.user.user_permissions.add(permission)

    @classmethod
    def tearDownClass(cls):
        cls.user.delete()
        super().tearDownClass()

    def setUp(self):
        self.client.login(
            username='test_user',
            password='test_password'
        )

        self.order = Order.objects.create(
            user=self.user,
            delivery_address='Test address',
            promocode='TEST2026'
        )

    def tearDown(self):
        self.order.delete()

    def test_order_details(self):
        response = self.client.get(
            reverse(
                'shopapp:order_detail',
                kwargs={'pk': self.order.pk}
            )
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Test address')
        self.assertContains(response, 'TEST2026')
        self.assertEqual(
            response.context['order'].pk,
            self.order.pk
        )


class OrdersExportTestCase(TestCase):

    fixtures = [
        'users.json',
        'products.json',
        'orders.json',
    ]

    @classmethod
    def setUpClass(cls):
        super().setUpClass()

        cls.staff_user = User.objects.create_user(
            username='staff_user',
            password='staff_password',
            is_staff=True
        )

    @classmethod
    def tearDownClass(cls):
        cls.staff_user.delete()
        super().tearDownClass()

    def setUp(self):
        self.client.login(
            username='staff_user',
            password='staff_password'
        )

    def test_orders_export(self):
        response = self.client.get(
            reverse('shopapp:orders_export')
        )

        self.assertEqual(response.status_code, 200)

        data = response.json()

        expected_orders = []

        for order in Order.objects.prefetch_related('products'):
            expected_orders.append({
                'id': order.id,
                'delivery_address': order.delivery_address,
                'promocode': order.promocode,
                'user_id': order.user_id,
                'product_ids': [
                    product.id for product in order.products.all()
                ],
            })

        self.assertEqual(
            data,
            {'orders': expected_orders}
        )
