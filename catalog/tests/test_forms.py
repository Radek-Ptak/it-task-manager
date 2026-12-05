from datetime import timedelta

from django.test import TestCase
from django.utils import timezone

from catalog.forms import TaskForm, WorkerCreationForm
from catalog.models import TaskType, Task


class FormsTests(TestCase):
    def test_task_form_is_valid(self):
        task_type = TaskType.objects.create(name="Bug")
        form_data = {
            "name": "Test task",
            "description": "Long enough description",
            "deadline": timezone.localdate() + timedelta(days=1),
            "priority": Task.Priority.MEDIUM,
            "task_type": task_type.pk,
        }
        form = TaskForm(data=form_data)
        self.assertTrue(form.is_valid())
        self.assertEqual(form.cleaned_data["name"], form_data["name"])
        self.assertEqual(form.cleaned_data["priority"], form_data["priority"])
        self.assertEqual(form.cleaned_data["task_type"], task_type)
        self.assertFalse(form.cleaned_data["is_completed"])

    def test_task_form_empty_is_invalid(self):
        form = TaskForm(data={})
        self.assertFalse(form.is_valid())

    def test_task_form_rejects_short_name(self):
        task_type = TaskType.objects.create(name="Bug")
        form_data = {
            "name": "ab",
            "description": "Long enough description",
            "deadline": timezone.localdate() + timedelta(days=1),
            "priority": Task.Priority.MEDIUM,
            "task_type": task_type.pk,
        }
        form = TaskForm(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn("name", form.errors)

    def test_task_form_rejects_short_description(self):
        task_type = TaskType.objects.create(name="Bug")
        form_data = {
            "name": "Test task",
            "description": "too short",
            "deadline": timezone.localdate() + timedelta(days=1),
            "priority": Task.Priority.MEDIUM,
            "task_type": task_type.pk,
        }
        form = TaskForm(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn("description", form.errors)

    def test_work_form_is_valid(self):
        form_data = {
            "username": "new_user",
            "first_name": "first_name",
            "last_name": "last_name",
            "email": "ew_user@example.com",
            "position": None,
            "phone_number": "",
            "password1": "user12test",
            "password2": "user12test",
        }
        form = WorkerCreationForm(data=form_data)
        self.assertTrue(form.is_valid())
        self.assertEqual(form.cleaned_data, form_data)

    def test_worker_creation_form_empty_is_invalid(self):
        form = WorkerCreationForm(data={})
        self.assertFalse(form.is_valid())

    def test_worker_creation_form_rejects_invalid_phone_number(self):
        form_data = {
            "username": "new_user",
            "first_name": "first_name",
            "last_name": "last_name",
            "email": "new_user@example.com",
            "phone_number": "123ABC789",
            "position": "",
            "password1": "Orbit!Cactus_5831",
            "password2": "Orbit!Cactus_5831",
        }
        form = WorkerCreationForm(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn("phone_number", form.errors)
