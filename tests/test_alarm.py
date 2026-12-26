"""The alarm: what it shouts, what it keeps quiet, and where it sends."""
import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "night"))
import alarm  # noqa: E402

T0 = 1_800_000_000
DISCORD = "https://discord.com/api/webhooks/1/secret-part"


def item(kind, spec="offline-conflicts", text="why"):
    return {"kind": kind, "id": spec, "text": text, "commands": []}


class Alarm(unittest.TestCase):
    def setUp(self):
        self.box = tempfile.TemporaryDirectory()
        self.home, self.shop = Path(self.box.name) / "home", Path(self.box.name) / "shop"
        (self.home / "night").mkdir(parents=True)
        (self.shop / ".stip").mkdir(parents=True)
        (self.home / "PROJECTS.md").write_text(f"# Projects\n\nText.\n\n| Project | Folder | Base |\n|---|---|---|\n| shop | `{self.shop}` | `main` |\n\n| Other | Table |\n|---|---|\n| a | b |\n")
        self.engine({"run": {"state": "idle"}, "specs": [], "needs_you": []})
        quiet = mock.patch.object(alarm, "disk", return_value=[])
        quiet.start()
        self.addCleanup(quiet.stop)
        self.addCleanup(self.box.cleanup)

    def engine(self, model=None, script=None):
        (self.shop / ".stip/stip.py").write_text(script or f"import json\nprint(json.dumps({model!r}))\n")

    def go(self, now=T0, sent=None, *args):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err), mock.patch.object(alarm, "send", side_effect=sent) as send:
            code = alarm.main(list(args), self.home, now)
        self.calls = send.call_args_list
        return code, out.getvalue(), err.getvalue()

    def test_nothing_to_say_is_silence(self):
        self.assertEqual(self.go(), (0, "", ""))
        self.assertEqual(self.calls, [])

    def test_once_then_again_after_three_days(self):
        self.engine({"run": {"state": "idle"}, "specs": [], "needs_you": [item("question", text="Keep\n both notes?")]})
        self.assertIn("**shop**: `offline-conflicts` asks you something. Keep both notes?", self.go()[1])
        self.assertEqual(self.go(T0 + 600)[1], "")
        self.assertEqual(self.go(T0 + 2 * 86400)[1], "")
        self.assertIn("offline-conflicts", self.go(T0 + 3 * 86400)[1])

    def test_solved_then_back_is_new(self):
        self.engine({"needs_you": [item("error")]})
        self.assertIn("stopped", self.go()[1])
        self.engine({"needs_you": []})
        self.go(T0 + 600)
        self.engine({"needs_you": [item("error")]})
        self.assertIn("stopped", self.go(T0 + 1200)[1])

    def test_what_can_wait_waits(self):
        self.engine({"run": {"state": "idle"}, "specs": [{"id": "links", "status": "approved"}], "needs_you": [item("review"), item("approve", "draft"), item("warning", "x")]})
        self.assertEqual(self.go()[1], "")
        self.assertIn("no night has built it: links", self.go(T0 + 12 * 3600)[1])
        self.assertIn("waits for you", self.go(T0 + 24 * 3600)[1])

    def test_a_night_that_died(self):
        self.engine({"run": {"state": "interrupted", "label": "run interrupted · last sign of life 2 h ago"}})
        self.assertIn("the night stopped on the way (run interrupted · last sign of life 2 h ago)", self.go()[1])

    def test_a_red_check_only_when_the_engine_gave_up(self):
        spec = {"id": "offline-conflicts", "status": "pr", "proven": True, "ci": {"state": "fail", "budget_left": True}}
        self.engine({"specs": [spec], "needs_you": [item("ci")]})
        self.assertEqual(self.go()[1], "")
        self.engine({"specs": [{**spec, "ci": {"state": "fail", "budget_left": False}}], "needs_you": [item("ci")]})
        self.assertIn("gave up", self.go()[1])

    def test_an_unreadable_project_is_a_problem(self):
        self.engine(script="import sys\nsys.exit('boom')\n")
        self.assertIn("**shop**: its state cannot be read: boom.", self.go()[1])
        (self.shop / ".stip/stip.py").unlink()
        self.assertIn("no Stip engine", self.go(T0 + 4 * 86400)[1])

    def test_not_sent_is_not_forgotten(self):
        self.engine({"needs_you": [item("error")]})
        (self.home / "night/address").write_text(DISCORD + "\n")
        code, _, err = self.go(T0, OSError(f"no route to {DISCORD}"))
        self.assertEqual(code, 1)
        self.assertNotIn("secret-part", err)
        self.assertEqual(self.go(T0 + 600)[0], 0)
        self.assertEqual(self.calls[0].args[1], DISCORD)

    def test_looking_changes_nothing(self):
        self.engine({"needs_you": [item("error"), item("review")]})
        out = self.go(T0, None, "--now")[1]
        self.assertIn("stopped", out)
        self.assertIn("waits for you", out)
        self.assertEqual(self.calls, [])
        self.assertFalse((self.home / "night/memory.json").exists())

    def test_before_the_first_turn(self):
        (self.home / "PROJECTS.md").unlink()
        self.assertEqual(self.go()[0], 2)

    def test_each_address_gets_its_own_shape(self):
        seen = []

        def opener(request, timeout):
            seen.append((request.full_url, request.get_header("Content-type"), request.data.decode(), request.get_header("User-agent")))
            return io.BytesIO(b"")

        for address in (DISCORD, "https://hooks.slack.com/services/a/b", "https://ntfy.sh/my-topic"):
            alarm.send("hé @everyone", address, opener)
        self.assertEqual(json.loads(seen[0][2]), {"content": "hé @everyone", "allowed_mentions": {"parse": []}})
        self.assertEqual(json.loads(seen[1][2]), {"text": "hé @everyone"})
        self.assertEqual(seen[2][1:3], ("text/plain; charset=utf-8", "hé @everyone"))
        self.assertEqual({s[3] for s in seen}, {"va-ronfler"})
        with self.assertRaises(ValueError):
            alarm.send("x", "http://example.com", opener)


class Disk(unittest.TestCase):
    def test_full(self):
        use = mock.Mock(used=90 * 10**9, total=100 * 10**9, free=10 * 10**9)
        with mock.patch.object(alarm.shutil, "disk_usage", return_value=use):
            self.assertEqual([s for _, _, s in alarm.disk()], ["**Disk**: 90% full, 10 GB left."])
        use.used = 50 * 10**9
        with mock.patch.object(alarm.shutil, "disk_usage", return_value=use):
            self.assertEqual(list(alarm.disk()), [])


if __name__ == "__main__":
    unittest.main()
