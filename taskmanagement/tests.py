from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Task

User = get_user_model()


class TaskOwnershipTests(APITestCase):
    def setUp(self):
        self.alice = User.objects.create_user("alice", "alice@example.com", "pass12345")
        self.bob = User.objects.create_user("bob", "bob@example.com", "pass12345")
        self.alice_task = Task.objects.create(title="Alice's task", owner=self.alice)
        self.bob_task = Task.objects.create(title="Bob's task", owner=self.bob)

    def test_requires_login(self):
        res = self.client.get("/api/tasks/")
        self.assertEqual(res.status_code, status.HTTP_403_FORBIDDEN)

    def test_list_only_returns_own_tasks(self):
        self.client.force_authenticate(self.alice)
        res = self.client.get("/api/tasks/")
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual([t["title"] for t in res.data], ["Alice's task"])

    def test_cannot_read_update_or_delete_other_users_task(self):
        self.client.force_authenticate(self.alice)
        url = f"/api/tasks/{self.bob_task.id}/"
        self.assertEqual(self.client.get(url).status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(
            self.client.patch(url, {"title": "hacked"}).status_code,
            status.HTTP_404_NOT_FOUND,
        )
        self.assertEqual(self.client.delete(url).status_code, status.HTTP_404_NOT_FOUND)
        self.bob_task.refresh_from_db()
        self.assertEqual(self.bob_task.title, "Bob's task")

    def test_create_assigns_owner_from_session(self):
        self.client.force_authenticate(self.alice)
        res = self.client.post("/api/tasks/", {"title": "New"})
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Task.objects.get(id=res.data["id"]).owner, self.alice)


class AuthTests(APITestCase):
    def test_signup_then_login(self):
        res = self.client.post(
            "/api/signup/",
            {"username": "carol", "email": "carol@example.com", "password": "pass12345"},
        )
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        res = self.client.post("/api/login/", {"username": "carol", "password": "pass12345"})
        self.assertEqual(res.status_code, status.HTTP_200_OK)

    def test_login_with_wrong_password_fails(self):
        User.objects.create_user("dave", "dave@example.com", "pass12345")
        res = self.client.post("/api/login/", {"username": "dave", "password": "wrong"})
        self.assertEqual(res.status_code, status.HTTP_401_UNAUTHORIZED)
