import json

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import SimpleTestCase, override_settings

from api.views.efiling_submit_view import EFilingSubmitView

PDF_BYTES = b"%PDF-1.4\n" + b"0" * 300
PNG_BYTES = b"\x89PNG\r\n\x1a\n" + b"0" * 300
JPG_BYTES = b"\xff\xd8\xff\xe0" + b"0" * 300
DOCUMENTS = json.dumps([])


@override_settings(EFILING_ALLOWED_FILE_EXTENSIONS=("pdf", "jpg", "jpeg", "png"))
class EFilingUploadValidationTests(SimpleTestCase):
    def setUp(self):
        self.view = EFilingSubmitView()

    def _errors(self, files, documents=DOCUMENTS):
        return self.view._get_validation_errors(files, documents)

    def _assert_error(self, response, message):
        self.assertIsNotNone(response)
        self.assertEqual(response.status_code, 400)
        self.assertIn(message, response.content.decode())

    def test_valid_files_pass(self):
        files = [
            SimpleUploadedFile("a.pdf", PDF_BYTES),
            SimpleUploadedFile("b.png", PNG_BYTES),
            SimpleUploadedFile("c.JPG", JPG_BYTES),
        ]
        self.assertIsNone(self._errors(files))

    def test_invalid_json_documents(self):
        self._assert_error(self._errors([], "not json"), "Invalid json")

    def test_too_many_files(self):
        files = [SimpleUploadedFile(f"f{i}.pdf", PDF_BYTES) for i in range(31)]
        self._assert_error(self._errors(files), "Too many files")

    def test_empty_file(self):
        self._assert_error(
            self._errors([SimpleUploadedFile("a.pdf", b"")]), "empty"
        )

    def test_single_file_too_large(self):
        big = SimpleUploadedFile("a.pdf", PDF_BYTES + b"0" * (10 * 1024 * 1024))
        self._assert_error(self._errors([big]), "Filesize limit exceeded")

    def test_total_size_too_large(self):
        chunk = b"%PDF" + b"0" * (6 * 1024 * 1024)
        files = [SimpleUploadedFile("a.pdf", chunk), SimpleUploadedFile("b.pdf", chunk)]
        self._assert_error(self._errors(files), "total Files size limit")

    def test_disallowed_extension(self):
        self._assert_error(
            self._errors([SimpleUploadedFile("a.exe", PDF_BYTES)]), "Wrong file format"
        )

    def test_missing_extension(self):
        self._assert_error(
            self._errors([SimpleUploadedFile("pdf", PDF_BYTES)]), "Wrong file format"
        )

    def test_content_does_not_match_extension(self):
        self._assert_error(
            self._errors([SimpleUploadedFile("a.pdf", PNG_BYTES)]), "Unsupported file type"
        )

    def test_plain_text_renamed_to_pdf(self):
        self._assert_error(
            self._errors([SimpleUploadedFile("a.pdf", b"just some text" * 30)]),
            "Unsupported file type",
        )
