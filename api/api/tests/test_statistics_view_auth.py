"""
Authorization tests for POST /api/v1/statistics.
manage.py test api/tests/ should run this.
"""

import json
from unittest import mock

from django.test import SimpleTestCase, override_settings
from rest_framework.test import APIClient

from api.models.user import User

URL = "/api/v1/statistics"
RENDER = "api.views.statistics_view.render_pdf"
AUTHORIZED = json.dumps([{"email": "stats@example.com", "username": "stats-user"}])


class StatisticsPostAuthTest(SimpleTestCase):
    def setUp(self):
        self.client = APIClient()

    def _post(self, user):
        if user:
            self.client.force_authenticate(user=user)
        return self.client.post(URL, {"html": "<h1>x</h1>"}, format="json")

    @override_settings(STATS_AUTHORIZED_LIST=AUTHORIZED)
    def test_unlisted_user_is_forbidden(self):
        user = User(username="other-user", email="other@example.com")
        with mock.patch(RENDER, return_value=b"%PDF") as render:
            response = self._post(user)
        self.assertEqual(response.status_code, 403)
        render.assert_not_called()

    @override_settings(STATS_AUTHORIZED_LIST=AUTHORIZED)
    def test_listed_user_gets_pdf(self):
        user = User(username="stats-user", email="stats@example.com")
        with mock.patch(RENDER, return_value=b"%PDF") as render:
            response = self._post(user)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Type"], "application/pdf")
        render.assert_called_once()

    @override_settings(STATS_AUTHORIZED_LIST=AUTHORIZED)
    def test_anonymous_user_is_rejected(self):
        with mock.patch(RENDER, return_value=b"%PDF") as render:
            response = self._post(None)
        self.assertIn(response.status_code, (401, 403))
        render.assert_not_called()
