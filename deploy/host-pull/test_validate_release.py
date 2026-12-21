import json
import unittest

from validate_release import LIMIT, REGISTRY, REPOSITORY, validate


class ReleaseManifestTests(unittest.TestCase):
    def setUp(self):
        self.manifest = {
            "schema_version": 1,
            "repository": REPOSITORY,
            "commit": "a" * 40,
            "backend_image": REGISTRY + "mobidf-backend@sha256:" + "b" * 64,
            "frontend_image": REGISTRY + "mobidf-frontend@sha256:" + "c" * 64,
        }

    def parse(self):
        return validate(json.dumps(self.manifest).encode("utf-8"))

    def test_accepts_only_exact_refs(self):
        self.assertEqual(self.parse(), self.manifest)

    def test_rejects_mutable_tag(self):
        self.manifest["frontend_image"] = REGISTRY + "mobidf-frontend:latest"
        with self.assertRaises(ValueError):
            self.parse()

    def test_rejects_other_registry_or_swapped_names(self):
        for value in ("registry.example/mobidf-backend@sha256:" + "b" * 64, self.manifest["frontend_image"]):
            with self.subTest(value=value):
                self.manifest["backend_image"] = value
                with self.assertRaises(ValueError):
                    self.parse()

    def test_rejects_additional_secret_or_shell_fields(self):
        self.manifest["POSTGRES_PASSWORD"] = "fixture"
        with self.assertRaises(ValueError):
            self.parse()

    def test_rejects_ambiguous_boolean_version_and_commit_ref(self):
        self.manifest["schema_version"] = True
        with self.assertRaises(ValueError):
            self.parse()
        self.manifest["schema_version"] = 1
        self.manifest["commit"] = "main"
        with self.assertRaises(ValueError):
            self.parse()

    def test_rejects_malformed_duplicate_or_oversize_input(self):
        for data in (b"\xff", b'{"commit":0,"commit":1}', b" " * (LIMIT + 1)):
            with self.subTest(size=len(data)):
                with self.assertRaises(ValueError):
                    validate(data)


if __name__ == "__main__":
    unittest.main()
