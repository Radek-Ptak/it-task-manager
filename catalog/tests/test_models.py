from datetime import date

from django.contrib.auth import get_user_model
from django.test import TestCase

from catalog.models import Position, TaskType, Task


class ModelsTestCase(TestCase):
    def test_position_str(self):
        position = Position.objects.create(
            name="test_name",
        )
        self.assertEqual(
            str(position),
            f"{position.name}"
        )

    def test_workers_str(self):
        position = Position.objects.create(
            name="test_name",
        )
        worker = get_user_model().objects.create(
            username="test_username",
            password="test123",
            first_name="test_first",
            last_name="test_last",
            position=position,
        )
        self.assertEqual(
            str(worker),
            f"{worker.position.name} ({worker.username}"
            f" {worker.first_name} {worker.last_name} No phone number)"
        )

    def test_create_worker_with_phone_number(self):
        username = "test_username"
        password = "test123"
        phone_number = "+48123456789"
        worker = get_user_model().objects.create_user(
            username=username,
            password=password,
            phone_number=phone_number,
        )
        self.assertEqual(
            worker.phone_number, phone_number
        )
        self.assertTrue(
            worker.check_password(password)
        )

    def test_task_type_str(self):
        task_type = TaskType.objects.create(
            name="test_name",
        )
        self.assertEqual(
            str(task_type),
            f"{task_type.name}"
        )

    def test_task_str(self):
        username = "test_username"
        password = "test123"
        worker = get_user_model().objects.create_user(
            username=username,
            password=password,
        )
        task_type = TaskType.objects.create(
            name="test_name",
        )
        task = Task.objects.create(
            name="test_name",
            description="test_description",
            deadline=date(2030, 1, 1),
            priority=Task.Priority.HIGH,
            task_type=task_type,
            created_by=worker,
        )
        self.assertEqual(
            str(task),
            f"{task.name} - {task.get_priority_display()}"
        )
