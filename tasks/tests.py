from datetime import timedelta

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from tasks.forms import TagForm, TaskForm
from tasks.models import Tag, Task


class TaskTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.task = Task.objects.create(title="Main task")
        cls.tag = Tag.objects.create(name="Study")

    def test_task_str(self):
        self.assertEqual(str(self.task), "Main task")

    def test_task_ordering(self):
        new_task = Task.objects.create(title="New task")
        done_task = Task.objects.create(title="Done task", is_completed=True)
        old_done_task = Task.objects.create(title="Old done task", is_completed=True)

        old_date = timezone.now() - timedelta(days=1)
        Task.objects.filter(pk__in=[self.task.pk, old_done_task.pk]).update(
            created_at=old_date
        )

        self.assertEqual(
            list(Task.objects.all()),
            [new_task, self.task, done_task, old_done_task],
        )

    def test_task_form_requires_title(self):
        form = TaskForm(data={})

        self.assertFalse(form.is_valid())
        self.assertIn("title", form.errors)

    def test_task_form_with_deadline(self):
        form = TaskForm(data={"title": "New task", "deadline": "2026-12-15T18:30"})

        self.assertTrue(form.is_valid(), form.errors)
        task = form.save()
        deadline = timezone.localtime(task.deadline)
        self.assertEqual(deadline.strftime("%Y-%m-%dT%H:%M"), "2026-12-15T18:30")
        self.assertEqual(form.fields["deadline"].widget.input_type, "datetime-local")
        self.assertIn(
            'value="2026-12-15T18:30"', str(TaskForm(instance=task)["deadline"])
        )

    def test_task_form_saves_tags(self):
        other_tag = Tag.objects.create(name="Work")
        form = TaskForm(data={"title": "New task", "tags": [self.tag.pk, other_tag.pk]})

        self.assertTrue(form.is_valid(), form.errors)
        task = form.save()
        self.task.tags.add(self.tag)

        self.assertEqual(list(task.tags.all()), [self.tag, other_tag])
        self.assertIn(self.task, self.tag.tasks.all())
        self.assertIn(task, self.tag.tasks.all())

    def test_task_list(self):
        self.task.tags.add(self.tag)
        response = self.client.get(reverse("tasks:task-list"))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "tasks/task_list.html")
        self.assertContains(response, self.task.title)
        self.assertContains(response, self.tag.name)

    def test_create_task(self):
        response = self.client.post(
            reverse("tasks:task-create"),
            data={
                "title": "New task",
                "description": "Read a book",
                "tags": [self.tag.pk],
            },
        )

        self.assertRedirects(response, reverse("tasks:task-list"))
        self.assertEqual(Task.objects.count(), 2)
        task = Task.objects.get(title="New task")
        self.assertEqual(task.description, "Read a book")
        self.assertEqual(list(task.tags.all()), [self.tag])

    def test_update_task(self):
        response = self.client.post(
            reverse("tasks:task-update", kwargs={"pk": self.task.pk}),
            data={"title": "Updated task", "tags": [self.tag.pk]},
        )
        self.task.refresh_from_db()

        self.assertRedirects(response, reverse("tasks:task-list"))
        self.assertEqual(Task.objects.count(), 1)
        self.assertEqual(self.task.title, "Updated task")
        self.assertEqual(list(self.task.tags.all()), [self.tag])

    def test_delete_task(self):
        response = self.client.post(
            reverse("tasks:task-delete", kwargs={"pk": self.task.pk})
        )

        self.assertRedirects(response, reverse("tasks:task-list"))
        self.assertFalse(Task.objects.filter(pk=self.task.pk).exists())

    def test_complete_and_undo_task(self):
        url = reverse("tasks:task-toggle", kwargs={"pk": self.task.pk})

        response = self.client.post(url)
        self.task.refresh_from_db()
        self.assertTrue(self.task.is_completed)
        self.assertRedirects(response, reverse("tasks:task-list"))

        response = self.client.post(url)
        self.task.refresh_from_db()
        self.assertFalse(self.task.is_completed)
        self.assertRedirects(response, reverse("tasks:task-list"))

    def test_toggle_requires_post(self):
        response = self.client.get(
            reverse("tasks:task-toggle", kwargs={"pk": self.task.pk})
        )
        self.task.refresh_from_db()

        self.assertEqual(response.status_code, 405)
        self.assertFalse(self.task.is_completed)

    def test_task_pagination(self):
        for number in range(10):
            Task.objects.create(title=f"Task {number}")

        url = reverse("tasks:task-list")
        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["paginator"].count, 11)
        self.assertEqual(len(response.context["task_list"]), 10)
        self.assertContains(response, 'href="?page=2"')

        response = self.client.get(url, {"page": 2})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context["task_list"]), 1)


class TagTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.tag = Tag.objects.create(name="Study")

    def test_tag_str(self):
        self.assertEqual(str(self.tag), "Study")

    def test_tag_ordering(self):
        work_tag = Tag.objects.create(name="Work")
        home_tag = Tag.objects.create(name="Home")

        self.assertEqual(list(Tag.objects.all()), [home_tag, self.tag, work_tag])

    def test_tag_form_requires_name(self):
        form = TagForm(data={})

        self.assertFalse(form.is_valid())
        self.assertIn("name", form.errors)

    def test_tag_list(self):
        response = self.client.get(reverse("tasks:tag-list"))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "tasks/tag_list.html")
        self.assertContains(response, self.tag.name)

    def test_create_tag(self):
        response = self.client.post(reverse("tasks:tag-create"), data={"name": "Work"})

        self.assertRedirects(response, reverse("tasks:tag-list"))
        self.assertEqual(Tag.objects.count(), 2)
        self.assertTrue(Tag.objects.filter(name="Work").exists())

    def test_update_tag(self):
        response = self.client.post(
            reverse("tasks:tag-update", kwargs={"pk": self.tag.pk}),
            data={"name": "Work"},
        )
        self.tag.refresh_from_db()

        self.assertRedirects(response, reverse("tasks:tag-list"))
        self.assertEqual(Tag.objects.count(), 1)
        self.assertEqual(self.tag.name, "Work")

    def test_delete_tag(self):
        task = Task.objects.create(title="Main task")
        task.tags.add(self.tag)
        response = self.client.post(
            reverse("tasks:tag-delete", kwargs={"pk": self.tag.pk})
        )

        self.assertRedirects(response, reverse("tasks:tag-list"))
        self.assertFalse(Tag.objects.filter(pk=self.tag.pk).exists())
        self.assertTrue(Task.objects.filter(pk=task.pk).exists())
        self.assertEqual(task.tags.count(), 0)

    def test_tag_pagination(self):
        for number in range(10):
            Tag.objects.create(name=f"Tag {number}")

        url = reverse("tasks:tag-list")
        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["paginator"].count, 11)
        self.assertEqual(len(response.context["tag_list"]), 10)
        self.assertContains(response, 'href="?page=2"')

        response = self.client.get(url, {"page": 2})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context["tag_list"]), 1)
