"""Offline checks for saved settings and task restrictions. Run with python3 tests/test-routing.py."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from configure import LABELS, display_names


class RoutingTests(unittest.TestCase):
    def setUp(self):
        home = tempfile.TemporaryDirectory()
        self.addCleanup(home.cleanup)
        self.config = Path(home.name) / "micr-research" / "config.json"
        self.env = dict(HOME=home.name, PATH=home.name, XDG_CONFIG_HOME=home.name,
                        PYTHONDONTWRITEBYTECODE="1", EXA_API_KEY="offline", YOU_API_KEY="offline")

    def cli(self, command, *, success=True):
        script, *args = command.split()
        if script == "rankings":
            args.append("--offline")
        run = subprocess.run([sys.executable, f"scripts/{script}.py", *args], env=self.env,
                             cwd=Path(__file__).resolve().parents[1], text=True, capture_output=True)
        if success:
            self.assertEqual(run.returncode, 0, run.stderr)
            return run.stdout
        self.assertNotEqual(run.returncode, 0)
        self.assertEqual(run.stdout, "")
        return run.stderr

    def test_select_narrow_and_reset(self):
        self.cli("configure save --skip deep-research")
        self.cli("rankings providers --only search=exa-auto --only deep-research=none")
        self.assertIn("search_api.py exa --", self.cli("rankings search --only search=exa"))
        self.assertIn("no overlap", self.cli("rankings search --only search=exa-lite", success=False))
        self.assertNotIn("you --", self.cli("rankings search"))
        self.assertIn("you --", self.cli("rankings news --only news=you"))
        self.cli("rankings providers --only search=default")
        self.assertIn("you --", self.cli("rankings search"))
        report = json.loads(self.cli("configure report"))
        self.assertEqual(report["providers"], {"deep-research": []})
        self.assertTrue(next(area for area in report["areas"] if area["id"] == "deep-research")["skipped"])
        self.assertIn("disabled", self.cli("rankings deep-research --only deep-research=gemini-api", success=False))

    def test_bad_selections_never_overwrite(self):
        self.cli("rankings providers --only search=exa")
        saved = self.config.read_bytes()
        for flags in ("--only search=typo", "--only wrong=exa", "--only search=you --only search=default"):
            self.cli(f"rankings providers {flags}", success=False)
            self.assertEqual(self.config.read_bytes(), saved)
        self.assertIn("exa-lite --", self.cli("rankings search --only search=exa-lite"))

    def test_gemini_selection_stays_within_the_available_tools(self):
        saved = self.cli("rankings providers --only deep-research=gemini")
        self.assertEqual(json.loads(saved), {"deep-research": ["gemini-api"]})
        self.assertIn("gemini-api unavailable", self.cli("rankings deep-research", success=False))

    def test_bad_configuration_never_restores_defaults(self):
        self.config.parent.mkdir()
        for source in ("{", "null", '{"providers":null}', '{"providers":{"search":["typo"]}}'):
            self.config.write_text(source)
            self.assertIn(str(self.config), self.cli("rankings search", success=False))
            self.assertEqual(self.config.read_text(), source)

    def test_webxtract_is_offered_only_once_installed(self):
        self.env["XDG_DATA_HOME"] = self.env["HOME"]
        self.assertIn("webxtract unavailable", self.cli("rankings extract --only extract=webxtract", success=False))
        folder = Path(self.env["HOME"]) / "micr-research" / "webxtract"
        folder.mkdir(parents=True)
        (folder / "current.json").write_text('{"version": "0.0.5", "file": "webxtract-0.0.5.mjs"}')
        (folder / "webxtract-0.0.5.mjs").touch()
        node = Path(self.env["HOME"]) / "node"
        node.touch(0o755)
        self.assertIn("scripts/webxtract.py", self.cli("rankings extract --only extract=webxtract"))

    def test_no_benchmark_outside_selection(self):
        self.cli("rankings providers --only extract=scrapling")
        error = self.cli("rankings benchmark extract --only extract=firecrawl", success=False)
        self.assertIn("no overlap", error)

    def test_first_run_introduces_the_skill_once(self):
        def first_run():
            run = subprocess.run([sys.executable, "scripts/configure.py", "notice"], env=self.env,
                                 cwd=Path(__file__).resolve().parents[1], text=True, capture_output=True)
            self.assertEqual(run.returncode, 0, run.stderr)
            return run.stderr

        intro = first_run()
        for expected in ("NOTICE [setup]", "| Web search | with an API key: Exa, You.com | Keenable (`keenable`)", "Brave (`bx`)", "Deep research ", "Ultra research ", "providers to use or avoid"):
            self.assertIn(expected, intro)
        # Hosts that show HTML get the same tools as a page, and every tool in it has a logo.
        page = Path(intro.split("\nPAGE ")[1].split(" (height ")[0]).read_text()
        areas = json.loads(page.split("const AREAS=")[1].split(";\n")[0])
        tools = {tool["name"]: tool["installed"] for area in areas for tool in area["tools"]}
        reported = {tool["name"]: tool["installed"] for area in json.loads(self.cli("configure report"))["areas"]
                    for tool in area["tools"]}
        self.assertEqual(tools, reported)
        logos = page.split("const LOGOS={")[1].split("\nconst tools=")[0]
        for name in tools:
            self.assertTrue(f'"{name}": [' in logos or f'LOGOS["{name}"]' in logos, name)
        self.assertEqual(first_run(), "")

    def test_user_guide_names_every_tool(self):
        guide = (Path(__file__).resolve().parents[1] / "README.md").read_text()
        for area in json.loads(self.cli("configure report"))["areas"]:
            for tool in area["tools"]:
                expected = LABELS[tool["name"]] if tool["name"].endswith(" API") else display_names([tool["name"]])
                self.assertIn(expected, guide)

    def test_declining_setup_silences_the_introduction(self):
        self.cli("configure save --skip all")
        run = subprocess.run([sys.executable, "scripts/configure.py", "notice"], env=self.env,
                             cwd=Path(__file__).resolve().parents[1], text=True, capture_output=True)
        self.assertEqual((run.returncode, run.stderr), (0, ""))


if __name__ == "__main__":
    unittest.main()
