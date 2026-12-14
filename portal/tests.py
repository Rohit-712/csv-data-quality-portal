from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client, TestCase
from django.urls import reverse

from .models import Dataset
from .quality import parse


class PortalTests(TestCase):
    def setUp(self):
        self.raw = b'ID,Name\r\n001,"A, B"\r\n001,C\r\n'
        self.client.post(reverse("upload"), {"file": SimpleUploadedFile("records.csv", self.raw)})
        self.data = Dataset.objects.get()
        self.pk = self.data.pk

    def test_duplicate_revalidation_and_exports(self):
        self.client.post(reverse("rules", args=[self.pk]), {"column_0": ["unique"], "version": 0})
        review = self.client.get(reverse("review", args=[self.pk]))
        self.assertEqual(review.context["flagged"], 2)
        download = reverse("export", args=[self.pk, "cleaned"])
        self.assertEqual(self.client.get(download).status_code, 302)
        response = self.client.post(reverse("edit", args=[self.pk]),
                                    {"row": 1, "column": 0, "value": "002", "version": 1}, follow=True)
        self.assertEqual(response.context["flagged"], 0)
        self.assertEqual(self.data.changes.get().before, "001")
        self.assertEqual(self.client.get(download).content, self.raw.replace(b"001", b"002", 1))
        self.assertEqual(self.client.get(reverse("export", args=[self.pk, "original"])).content, self.raw)

    def test_private_datasets(self):
        other = Client()
        self.assertEqual(other.get(reverse("review", args=[self.pk])).status_code, 404)
        self.assertEqual(other.post(reverse("edit", args=[self.pk])).status_code, 404)
        self.assertEqual(other.get(reverse("export", args=[self.pk, "original"])).status_code, 404)

    def test_stale_edit_and_invalid_cell(self):
        url = reverse("edit", args=[self.pk])
        edit = {"row": 1, "column": 1, "value": "New", "version": 0}
        self.assertEqual(self.client.post(url, edit).status_code, 302)
        self.assertEqual(self.client.post(url, edit).status_code, 409)
        self.assertEqual(self.client.post(url, {**edit, "row": -1}).status_code, 400)
        self.assertEqual(self.data.changes.count(), 1)

    def test_invalid_files(self):
        for raw in (b"a,a\n1,2", b"a,b\n1", b"a,b\n", b"a\n\xff"):
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                parse(raw)

    def test_sample(self):
        response = self.client.post(reverse("demo"), follow=True)
        self.assertEqual(response.context["flagged"], 4)
        self.assertEqual(response.context["score"], 50)

    def test_large_csv_round_trip(self):
        import csv
        import io

        headers = ["long_header_" + "x" * 300] + [f"column_{i}" for i in range(50)]
        long_value = "a" * (2 * 1024 * 1024 + 1)
        stream = io.StringIO(newline="")
        writer = csv.writer(stream)
        writer.writerow(headers)
        writer.writerow([long_value] + ["1"] * 50)
        writer.writerows([["1"] * 51] * 5000)
        raw = stream.getvalue().encode()
        response = self.client.post(reverse("upload"), {"file": SimpleUploadedFile("wide.csv", raw)})
        data = Dataset.objects.get(name="wide.csv")
        self.assertRedirects(response, reverse("review", args=[data.pk]), fetch_redirect_response=False)
        self.assertEqual((len(data.headers), len(data.rows)), (51, 5001))
        edited = long_value + "b"
        self.client.post(reverse("edit", args=[data.pk]), {
            "version": 0, "row": 1, "column": 0, "value": edited,
        })
        self.assertEqual(data.changes.get().column, headers[0])
        self.assertEqual(data.changes.get().after, edited)
        self.assertEqual(self.client.get(reverse("export", args=[data.pk, "original"])).content, raw)
        self.assertIn(edited.encode(), self.client.get(reverse("export", args=[data.pk, "cleaned"])).content)
