import tempfile
import unittest
from pathlib import Path

from app import create_app


class TaskApiTests(unittest.TestCase):
    def setUp(self):
        self.database = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
        self.database.close()
        self.app = create_app({"TESTING": True, "DATABASE": Path(self.database.name)})
        self.client = self.app.test_client()

    def tearDown(self):
        Path(self.database.name).unlink(missing_ok=True)

    def test_health_check(self):
        response = self.client.get("/api/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json(), {"status": "ok"})

    def test_create_and_get_task(self):
        created = self.client.post(
            "/api/tasks",
            json={"title": "Learn Flask", "completed": False},
        )
        self.assertEqual(created.status_code, 201)
        task = created.get_json()

        fetched = self.client.get(f"/api/tasks/{task['id']}")
        self.assertEqual(fetched.status_code, 200)
        self.assertEqual(fetched.get_json()["title"], "Learn Flask")

    def test_update_and_delete_task(self):
        created = self.client.post("/api/tasks", json={"title": "Draft"})
        task_id = created.get_json()["id"]

        updated = self.client.put(
            f"/api/tasks/{task_id}",
            json={"title": "Submitted", "completed": True},
        )
        self.assertEqual(updated.status_code, 200)
        self.assertTrue(updated.get_json()["completed"])

        deleted = self.client.delete(f"/api/tasks/{task_id}")
        self.assertEqual(deleted.status_code, 204)
        self.assertEqual(
            self.client.get(f"/api/tasks/{task_id}").status_code,
            404,
        )

    def test_invalid_task_title(self):
        response = self.client.post("/api/tasks", json={"title": "  "})
        self.assertEqual(response.status_code, 400)
        self.assertIn("Title", response.get_json()["error"])


if __name__ == "__main__":
    unittest.main()
