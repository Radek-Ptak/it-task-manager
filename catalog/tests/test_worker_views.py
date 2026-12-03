from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from catalog.models import Worker, Position

WORKER_LIST_URL = reverse("catalog:worker-list")
WORKER_CREATE_URL = reverse("catalog:worker-create")
WORKER_UPDATE_URL = reverse("catalog:worker-update", args=[1])
WORKER_UPDATE_PASSWORD_URL = reverse("catalog:password-change")
WORKER_DELETE_URL = reverse("catalog:worker-delete", args=[1])


class PublicWorkerTests(TestCase):
    def test_login_required(self):
        res = self.client.get(WORKER_LIST_URL)
        self.assertEqual(res.status_code, 302)

    def test_create_worker_redirects_anonymous_user(self):
        res = self.client.post(WORKER_CREATE_URL)
        self.assertEqual(res.status_code, 302)

    def test_update_worker_redirects_anonymous_user(self):
        res = self.client.get(WORKER_UPDATE_URL)
        self.assertEqual(res.status_code, 302)

    def test_delete_worker_redirects_anonymous_user(self):
        res = self.client.get(WORKER_DELETE_URL)
        self.assertEqual(res.status_code, 302)


class PrivateWorkerTests(TestCase):
    def setUp(self) -> None:
        self.user = get_user_model().objects.create_user(
            username="testuser",
            first_name="firstname",
            last_name="lastname",
            password="Unique-Test!4382",
            is_staff=True,
        )
        self.client.force_login(self.user)

    def test_retrieve_worker(self):
        Worker.objects.create_user(
            username="testuserone",
            first_name="firstname",
            last_name="lastname",
            password="Unique-Test!4382",
        )
        Worker.objects.create_user(
            username="testusertwo",
            first_name="firstname2",
            last_name="lastname2",
            password="Unique-Test!4385",
        )
        response = self.client.get(WORKER_LIST_URL)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "testuserone")
        self.assertContains(response, "testusertwo")

    def test_worker_creation_post(self):
        response = self.client.post(WORKER_CREATE_URL, data={
            "username": "newuser",
            "first_name": "firstname",
            "last_name": "lastname",
            "password1": "Unique-Test!4382",
            "password2": "Unique-Test!4382",
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Worker.objects.filter(username="newuser").exists())

    def test_worker_update_post(self):
        worker = Worker.objects.create_user(
            username="olduser",
            first_name="firstname",
            last_name="lastname",
            email="old@example.com",
        )
        url = reverse("catalog:worker-update", args=(worker.pk,))
        response = self.client.post(url, data={
            "first_name": "newfirstname",
            "last_name": "newlastname",
            "email": "new@example.com",
        })
        self.assertEqual(response.status_code, 302)
        worker.refresh_from_db()
        self.assertEqual(worker.first_name, "newfirstname")
        self.assertEqual(worker.email, "new@example.com")

    def test_worker_password_change_post(self):
        new_password = "Orbit!Cactus_5831"
        response = self.client.post(WORKER_UPDATE_PASSWORD_URL, data={
            "old_password": "Unique-Test!4382",
            "new_password1": new_password,
            "new_password2": new_password,
        })
        self.assertEqual(response.status_code, 302)
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password(new_password))

    def test_worker_delete_post(self):
        worker = Worker.objects.create_user(
            username="deleteuser",
            password="Safe!Pass_4821"
        )
        url = reverse("catalog:worker-delete", args=[worker.pk])
        response = self.client.post(url)
        self.assertEqual(response.status_code, 302)
        self.assertFalse(Worker.objects.filter(pk=worker.pk).exists())


class WorkerSearchTests(TestCase):
    def setUp(self) -> None:
        self.user = get_user_model().objects.create_user(
            username="testuser",
            first_name="firstname",
            last_name="lastname",
            password="Unique-Test!4382",
        )
        self.client.force_login(self.user)
        self.position = Position.objects.create(name="Developer")
        self.other_position = Position.objects.create(name="DevOps")
        self.worker = Worker.objects.create_user(
            username="anna_worker",
            first_name="Anna",
            position=self.position,
        )
        self.worker_two = Worker.objects.create_user(
            username="john_worker",
            first_name="John",
            position=self.other_position,
        )

    def test_search_worker_by_name(self):
        response = self.client.get(
            WORKER_LIST_URL,
            {"query": self.worker.first_name},
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.worker.first_name)
        self.assertNotContains(response, self.worker_two.first_name)

    def test_filter_worker_by_position(self):
        response = self.client.get(
            WORKER_LIST_URL,
            {"position": self.position.pk},
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.worker.username)
        self.assertNotContains(response, self.worker_two.username)


class NonStaffWorkerTests(TestCase):
    def setUp(self) -> None:
        self.user = get_user_model().objects.create_user(
            username="regular_user",
            password="Safe!Pass_4821",
            is_staff=False,
        )
        self.client.force_login(self.user)

    def test_non_staff_cannot_create_worker(self):
        response = self.client.post(WORKER_CREATE_URL)
        self.assertEqual(response.status_code, 403)
