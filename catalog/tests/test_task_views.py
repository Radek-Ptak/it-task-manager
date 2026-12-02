from datetime import date, timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from catalog.models import Task, TaskType

TASK_LIST_URL = reverse("catalog:task-list")
TASK_CREATE_URL = reverse("catalog:task-create")
TASK_UPDATE_URL = reverse("catalog:task-update", args=[1])
TASK_DELETE_URL = reverse("catalog:task-delete", args=[1])


class PublicTaskTests(TestCase):
    def test_login_required(self):
        res = self.client.get(TASK_LIST_URL)
        self.assertEqual(res.status_code, 302)

    def test_create_task_redirects_anonymous_user(self):
        res = self.client.get(TASK_CREATE_URL)
        self.assertEqual(res.status_code, 302)

    def test_update_task_redirects_anonymous_user(self):
        res = self.client.get(TASK_UPDATE_URL)
        self.assertEqual(res.status_code, 302)

    def test_delete_task_redirects_anonymous_user(self):
        res = self.client.get(TASK_DELETE_URL)
        self.assertEqual(res.status_code, 302)


class PrivateTaskTests(TestCase):
    def setUp(self) -> None:
        self.user = get_user_model().objects.create_user(
            username="testuser",
            password="test123",
        )
        self.client.force_login(self.user)

    def test_retrieve_tasks(self):
        task_type = TaskType.objects.create(name="Bug")
        Task.objects.create(
            name="task",
            description="description",
            deadline=date(year=2020, month=9, day=10),
            task_type=task_type,
            created_by=self.user,
        )
        Task.objects.create(
            name="task2",
            description="description",
            deadline=date(year=2020, month=9, day=10),
            task_type=task_type,
            created_by=self.user,
        )
        response = self.client.get(TASK_LIST_URL)
        self.assertEqual(response.status_code, 200)
        tasks = Task.objects.all()
        self.assertEqual(
            list(response.context["tasks"]),
            list(tasks),
        )
        self.assertTemplateUsed(response, "catalog/task_list.html")
        self.assertContains(response, "task")
        self.assertContains(response, "task2")

    def test_create_task_post(self):
        task_type = TaskType.objects.create(name="Bug")
        response = self.client.post(TASK_CREATE_URL, data={
            "name": "task",
            "description": "description",
            "deadline": timezone.localdate() + timedelta(days=1),
            "priority": Task.Priority.MEDIUM,
            "task_type": task_type.pk,
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Task.objects.filter(name="task").exists())

    def test_update_task_post(self):
        task_type = TaskType.objects.create(name="Bug")
        task = Task.objects.create(
            name="task",
            description="description long enough",
            deadline=timezone.localdate() + timedelta(days=1),
            task_type=task_type,
            created_by=self.user,
        )
        url = reverse("catalog:task-update", args=[task.pk])
        response = self.client.post(url, data={
            "name": "new task",
            "description": "new description",
            "deadline": timezone.localdate() + timedelta(days=1),
            "priority": Task.Priority.HIGH,
            "task_type": task_type.pk,
        })
        self.assertEqual(response.status_code, 302)
        task.refresh_from_db()
        self.assertEqual(task.name, "new task")
        self.assertEqual(task.description, "new description")
        self.assertEqual(task.priority, Task.Priority.HIGH)

    def test_delete_task_post(self):
        task_type = TaskType.objects.create(name="Bug")
        task = Task.objects.create(
            name="task",
            description="description",
            deadline=timezone.localdate() + timedelta(days=1),
            priority=Task.Priority.MEDIUM,
            task_type=task_type,
            created_by=self.user,
        )
        url = reverse("catalog:task-delete", args=[task.pk])
        response = self.client.post(url)
        self.assertEqual(response.status_code, 302)
        self.assertFalse(Task.objects.filter(pk=task.pk).exists())


class TaskSearchTest(TestCase):
    def setUp(self) -> None:
        self.user = get_user_model().objects.create_user(
            username="testuser",
            password="123test",
        )
        self.client.force_login(self.user)
        task_type = TaskType.objects.create(name="Bug")
        self.task = Task.objects.create(
            name="Fix login",
            description="Correct login validation",
            deadline=timezone.localdate() + timedelta(days=1),
            task_type=task_type,
            created_by=self.user,
        )
        self.task_two = Task.objects.create(
            name="Update layout",
            description="Improve the landing page",
            deadline=timezone.localdate() + timedelta(days=1),
            priority=Task.Priority.HIGH,
            task_type=task_type,
            created_by=self.user,
        )

    def test_search_task_by_name(self):
        response = self.client.get(
            reverse("catalog:task-list"),
            {"query": self.task.name},
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.task.name)
        self.assertNotContains(response, self.task_two.name)

    def test_filter_search_task_by_priority(self):
        response = self.client.get(
            reverse("catalog:task-list"),
            {"priority": Task.Priority.HIGH},
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            list(response.context["tasks"]),
            [self.task_two]
        )
