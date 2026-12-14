from unittest.mock import patch

from django.test import SimpleTestCase, override_settings
from rest_framework.test import APIClient


class UserInfoMimeTypesTests(SimpleTestCase):
    @override_settings(EFILING_ALLOWED_FILE_EXTENSIONS=("pdf", "jpg", "jpeg", "png", "unknownextension"))
    @patch("api.views.user_view.user_authorized_for_stats", return_value=False)
    def test_user_info_returns_unique_mime_types_for_allowed_extensions(self, _stats):
        response = APIClient().get("/api/v1/user-info/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.data["efiling_allowed_mime_types"],
            ["application/pdf", "image/jpeg", "image/png"],
        )

    @override_settings(EFILING_ALLOWED_FILE_EXTENSIONS=())
    @patch("api.views.user_view.user_authorized_for_stats", return_value=False)
    def test_empty_extension_list_returns_empty_mime_list(self, _stats):
        response = APIClient().get("/api/v1/user-info/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["efiling_allowed_mime_types"], [])

