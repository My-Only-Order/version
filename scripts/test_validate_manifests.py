import io
import json
import tempfile
import unittest
from pathlib import Path

from validate_manifests import main, validate_file, validate_manifest

NAME = "business-app-admin.json"


def valid_manifest():
    return {
        "version": "1.0.0",
        "apkUrl": (
            "https://raw.githubusercontent.com/My-Only-Order/version/"
            "refs/heads/main/business-app-admin.apk"
        ),
        "forceUpdate": False,
        "releaseNotes": "Bug fixes.",
    }


class ValidateManifestTest(unittest.TestCase):
    def assertProblem(self, problems, field):
        self.assertTrue(
            any(p.startswith(f"{NAME}: {field}:") for p in problems),
            f"expected a problem for {field!r}, got {problems!r}",
        )

    def test_valid_manifest(self):
        self.assertEqual(validate_manifest(NAME, valid_manifest()), [])

    def test_not_an_object(self):
        problems = validate_manifest(NAME, [valid_manifest()])
        self.assertEqual(len(problems), 1)
        self.assertIn("JSON object", problems[0])

    def test_missing_field(self):
        for field in ("version", "apkUrl", "forceUpdate", "releaseNotes"):
            with self.subTest(field=field):
                data = valid_manifest()
                del data[field]
                problems = validate_manifest(NAME, data)
                self.assertEqual(problems, [f"{NAME}: {field}: missing field"])

    def test_extra_field(self):
        data = valid_manifest()
        data["minVersion"] = "0.9.0"
        self.assertEqual(
            validate_manifest(NAME, data),
            [f"{NAME}: minVersion: unexpected field"],
        )

    def test_bad_version(self):
        for version in ("v1.0", "1.0", "1.0.0-beta", "v1.0.0", "1.0.0\n",
                        "1..0", "", 1, None):
            with self.subTest(version=version):
                data = valid_manifest()
                data["version"] = version
                problems = validate_manifest(NAME, data)
                self.assertEqual(len(problems), 1)
                self.assertProblem(problems, "version")

    def test_good_versions(self):
        for version in ("0.0.0", "1.0.0", "10.20.300"):
            with self.subTest(version=version):
                data = valid_manifest()
                data["version"] = version
                self.assertEqual(validate_manifest(NAME, data), [])

    def test_apk_url_wrong_apk(self):
        data = valid_manifest()
        data["apkUrl"] = data["apkUrl"].replace("admin.apk", "helper.apk")
        problems = validate_manifest(NAME, data)
        self.assertEqual(len(problems), 1)
        self.assertProblem(problems, "apkUrl")
        self.assertIn("business-app-admin.apk", problems[0])

    def test_apk_url_wrong_prefix(self):
        data = valid_manifest()
        data["apkUrl"] = "https://example.com/business-app-admin.apk"
        problems = validate_manifest(NAME, data)
        self.assertEqual(len(problems), 1)
        self.assertProblem(problems, "apkUrl")

    def test_apk_url_not_a_string(self):
        data = valid_manifest()
        data["apkUrl"] = None
        problems = validate_manifest(NAME, data)
        self.assertEqual(len(problems), 1)
        self.assertProblem(problems, "apkUrl")

    def test_non_boolean_force_update(self):
        for value in ("false", 0, 1, None):
            with self.subTest(value=value):
                data = valid_manifest()
                data["forceUpdate"] = value
                problems = validate_manifest(NAME, data)
                self.assertEqual(len(problems), 1)
                self.assertProblem(problems, "forceUpdate")

    def test_boolean_force_update(self):
        data = valid_manifest()
        data["forceUpdate"] = True
        self.assertEqual(validate_manifest(NAME, data), [])

    def test_bad_release_notes(self):
        for value in ("", None, 5, ["notes"]):
            with self.subTest(value=value):
                data = valid_manifest()
                data["releaseNotes"] = value
                problems = validate_manifest(NAME, data)
                self.assertEqual(len(problems), 1)
                self.assertProblem(problems, "releaseNotes")

    def test_reports_all_problems(self):
        data = {"version": "v1", "apkUrl": "http://x/y.apk", "forceUpdate": "no",
                "extra": 1}
        problems = validate_manifest(NAME, data)
        for field in ("releaseNotes", "extra", "version", "apkUrl",
                      "forceUpdate"):
            self.assertProblem(problems, field)


class FileAndMainTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def write(self, name, content):
        path = self.root / name
        if not isinstance(content, str):
            content = json.dumps(content)
        path.write_text(content, encoding="utf-8")
        return path

    def run_main(self):
        out = io.StringIO()
        code = main(self.root, out)
        return code, out.getvalue().splitlines()

    def test_invalid_json(self):
        path = self.write(NAME, "{not json")
        problems = validate_file(path)
        self.assertEqual(len(problems), 1)
        self.assertTrue(problems[0].startswith(f"{NAME}: invalid JSON:"))

    def test_main_all_valid(self):
        self.write(NAME, valid_manifest())
        helper = valid_manifest()
        helper["apkUrl"] = helper["apkUrl"].replace("admin", "helper")
        self.write("business-app-helper.json", helper)
        code, lines = self.run_main()
        self.assertEqual(code, 0)
        self.assertEqual(
            lines, [f"OK {NAME}", "OK business-app-helper.json"]
        )

    def test_main_reports_problems_in_every_file(self):
        bad = valid_manifest()
        bad["forceUpdate"] = "yes"
        self.write(NAME, bad)
        self.write("business-app-helper.json", "[]")
        code, lines = self.run_main()
        self.assertEqual(code, 1)
        self.assertTrue(any(l.startswith(f"{NAME}: forceUpdate:") for l in lines))
        self.assertTrue(
            any(l.startswith("business-app-helper.json:") for l in lines)
        )

    def test_main_no_manifests(self):
        code, lines = self.run_main()
        self.assertEqual(code, 1)
        self.assertEqual(len(lines), 1)


if __name__ == "__main__":
    unittest.main()
