from django.contrib.auth import get_user_model
from django.test import TestCase, Client
from django.urls import reverse


class AdminSiteTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.admin_user = get_user_model().objects.create_superuser(
            username="admin",
            password="testadmin",
        )
        self.client.force_login(self.admin_user)
        self.worker = get_user_model().objects.create_user(
            username="worker",
            password="testworker",
            phone_number="0123456789",
        )

    def test_worker_phone_number(self):
        """
        Test that the worker's phone number appears on the admin page.
        :return:
        """
        url = reverse("admin:catalog_worker_changelist")
        res = self.client.get(url)
        self.assertContains(res, self.worker.phone_number)

    def test_worker_detail_phone_number(self):
        """
        Test that the worker's phone number appears on the admin edit page.
        :return:
        """
        url = reverse(
            "admin:catalog_worker_change",
            args=[self.worker.id],
        )
        res = self.client.get(url)
        self.assertContains(res, self.worker.phone_number)
