"""Selected Django tests. The private fixture starts with four units.
self.post() orders two units and reuses the same request ID on retries.
"""

from django.test import TestCase

from .models import Order


class StoreTests(TestCase):
    # setUp and the HTTP helper are omitted from this excerpt.
    def test_retry_and_privacy(self):
        first = self.post().json()
        self.assertEqual(first, self.post().json())
        self.assertEqual(Order.objects.count(), 1)

        self.p.refresh_from_db()
        self.assertEqual(self.p.stock, 2)

        response = self.client.get(f"/api/orders/{first['token']}/").json()
        self.assertEqual(
            set(response),
            {"number", "status", "total", "currency", "method", "verified"},
        )

    def test_amount_and_stock_rollback(self):
        for changes in [
            {"total": 1},
            {"cart": {self.p.id: 1, "missing": 1}},
            {"cart": {self.p.id: 0}},
            {"cart": {self.p.id: 5}},
            {"cart": {self.p.id: True}},
            {"phone": "abc"},
        ]:
            self.assertEqual(self.post(**changes).status_code, 409)

        self.p.refresh_from_db()
        self.assertEqual(self.p.stock, 4)
        self.assertFalse(Order.objects.exists())
