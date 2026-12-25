from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

class AdminAccessTests(TestCase):
    def setUp(self):
        self.regular_user = get_user_model().objects.create_user(username="customer", password="test-password")
        self.admin_user = get_user_model().objects.create_superuser(username="admin", password="test-password")

    def test_anonymous_is_redirected(self):
        response = self.client.get(reverse("admin-dashboard"))
        self.assertEqual(response.status_code, 302)

    def test_regular_user_is_redirected(self):
        self.client.force_login(self.regular_user)
        response = self.client.get(reverse("admin-dashboard"))
        self.assertEqual(response.status_code, 302)

    def test_superuser_can_access_dashboard(self):
        self.client.force_login(self.admin_user)
        self.assertEqual(self.client.get(reverse("admin-dashboard")).status_code, 200)

import os
from unittest.mock import patch
from bootstrap_admin import bootstrap_admin

@patch.dict(os.environ, {'BOOTSTRAP_ADMIN_USERNAME': 'bootstrap_test', 'BOOTSTRAP_ADMIN_PASSWORD': 'Cloud-River-4982!'})
class BootstrapAdminTests(TestCase):
    def test_create_and_reset(self):
        bootstrap_admin()
        user = get_user_model().objects.get(username='bootstrap_test')
        self.assertTrue(user.is_superuser and user.is_staff and user.is_active)
        self.assertTrue(user.check_password('Cloud-River-4982!'))
        user.set_password('old')
        user.save()
        bootstrap_admin()
        user.refresh_from_db()
        self.assertTrue(user.check_password('Cloud-River-4982!'))

    def test_refuses_existing_nonadmin(self):
        get_user_model().objects.create_user(username='bootstrap_test', password='old')
        with self.assertRaises(ValueError):
            bootstrap_admin()
        user = get_user_model().objects.get(username='bootstrap_test')
        self.assertFalse(user.is_superuser)
        self.assertTrue(user.check_password('old'))

    def test_requires_credentials(self):
        with patch.dict(os.environ, {'BOOTSTRAP_ADMIN_PASSWORD': ''}):
            with self.assertRaises(ValueError):
                bootstrap_admin()


from django.contrib.auth.models import Group
from vehicle.models import Staff, Request

class StaffStatusTests(TestCase):
    def test_status_form_and_assignment_scope(self):
        group = Group.objects.create(name="STAFF")
        user = get_user_model().objects.create_user(username="worker")
        user.groups.add(group)
        staff = Staff.objects.create(user=user, address="test", mobile="0", status=True)
        job = Request.objects.create(staff=staff, category="Four Wheeler", vehicle_no="TEST", vehicle_name="Test", vehicle_model="Test", vehicle_brand="Test", problem_description="Test", status="Repairing")
        self.client.force_login(user)
        url = f"/staff-update-status/{job.pk}"
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["updateStatus"]["status"].value(), "Repairing")
        response = self.client.post(url, {"status": "Repairing Done"})
        self.assertEqual(response.status_code, 302)
        job.refresh_from_db()
        self.assertEqual(job.status, "Repairing Done")
        other = get_user_model().objects.create_user(username="other")
        other.groups.add(group)
        Staff.objects.create(user=other, address="test", mobile="0", status=True)
        self.client.force_login(other)
        self.assertEqual(self.client.get(url).status_code, 404)
        self.assertEqual(self.client.post(url, {"status": "Approved"}).status_code, 404)
        