"""The bench's wrapper and bench-ctl, run against a fake systemctl, a fake
journalctl and a fake harness: each test is one behaviour the role promises
(files/bench-run and files/bench-ctl)."""
import fcntl
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

FILES = os.path.join(os.path.dirname(os.path.abspath(__file__)), os.pardir, "files")
KEY = "kilo-secret-key-0123"

# Each fake records its name and its arguments, on one line, in $FAKE_LOG.
FAKE = """#!/bin/sh
printf '%s\\n' "$(basename "$0") $*" >> "$FAKE_LOG"
"""
FAKE_SYSTEMCTL = FAKE + """case $* in
  *MainPID*) echo "${FAKE_PID:-0}" ;;
  *" show "*) echo "$FAKE_STATE" ;;
esac
"""
FAKE_ID = """#!/bin/sh
if [ "$*" = -u ]; then echo "$FAKE_UID"; else echo 1234; fi
"""
# The harness records what it was given, and what the environment held.
FAKE_HARNESS = """import json, os, sys
with open(os.environ["FAKE_HARNESS_OUT"], "w") as f:
    json.dump({"argv": sys.argv[1:], "key": os.environ.get("KILO_API_KEY")}, f)
"""


def write(path, text, mode=0o644):
    with open(path, "w") as f:
        f.write(text)
    os.chmod(path, mode)


class Fakes(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.dir)
        self.bin = os.path.join(self.dir, "bin")
        os.mkdir(self.bin)
        for name, text in (("systemctl", FAKE_SYSTEMCTL), ("journalctl", FAKE),
                           ("id", FAKE_ID)):
            write(os.path.join(self.bin, name), text, 0o755)
        self.log = os.path.join(self.dir, "log")
        self.env = {**os.environ, "PATH": self.bin + os.pathsep + os.environ["PATH"],
                    "FAKE_LOG": self.log, "FAKE_UID": "0", "FAKE_STATE": "inactive"}

    def calls(self):
        if not os.path.exists(self.log):
            return []
        with open(self.log) as f:
            return f.read().splitlines()


class BenchCtl(Fakes):
    def setUp(self):
        super().setUp()
        self.ctl = os.path.join(self.dir, "bench-ctl")
        # bench-ctl sets its own PATH: the copy under test gets the fakes first.
        with open(os.path.join(FILES, "bench-ctl")) as f:
            script = f.read()
        self.assertIn("\nPATH=/", script)
        write(self.ctl, script.replace("\nPATH=", "\nPATH=" + self.bin + ":"), 0o755)
        self.bench = os.path.join(self.dir, "bench")
        os.mkdir(self.bench)
        write(os.path.join(self.dir, "bench-ctl.conf"),
              "crew_user=crew\n")
        write(os.path.join(self.bench, "bench-run.json"),
              json.dumps({"models": ["m1", "m2"], "only": ["t1", "t2"]}))

    def ctl_run(self, *args):
        return subprocess.run([self.ctl, *args], env=self.env, capture_output=True, text=True)

    def test_each_action_runs_one_fixed_command_for_the_workers_user(self):
        for action in ("start", "stop", "status", "logs"):
            open(self.log, "w").close()
            self.assertEqual(self.ctl_run(action).returncode, 0, action)
            last = self.calls()[-1]
            self.assertIn("crew-bench.service" if action != "logs" else "_UID=1234", last)
            self.assertEqual(last.startswith("journalctl"), action == "logs", action)
            if action != "logs":
                self.assertIn("--user -M crew@", last)

    def test_it_takes_one_known_action_and_nothing_else(self):
        for args in ((), ("start", "extra"), ("restart",), ("start", "stop"), ("",)):
            self.assertNotEqual(self.ctl_run(*args).returncode, 0, args)
        self.assertEqual(self.calls(), [])

    def test_it_refuses_to_run_as_another_user_than_root(self):
        self.env["FAKE_UID"] = "1000"
        self.assertNotEqual(self.ctl_run("start").returncode, 0)
        self.assertEqual(self.calls(), [])

    def active_run(self, *args):
        """A process that holds the arguments of a harness, as the unit's main
        process does once the wrapper has handed over."""
        child = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)", *args])
        self.addCleanup(lambda: (child.kill(), child.wait()))
        self.env.update({"FAKE_STATE": "active", "FAKE_PID": str(child.pid)})

    def test_start_refuses_while_a_run_is_active_and_names_what_it_runs(self):
        self.active_run("--models", "m1,m2", "--only", "t1,t2")
        done = self.ctl_run("start")
        self.assertNotEqual(done.returncode, 0)
        for word in ("m1,m2", "t1,t2"):
            self.assertIn(word, done.stderr)
        self.assertFalse([c for c in self.calls() if " start " in c])

    def test_the_refusal_names_the_active_run_not_the_run_file_written_since(self):
        self.active_run("--models", "m1,m2", "--only", "t1,t2")
        with open(os.path.join(self.bench, "bench-run.json"), "w") as f:
            json.dump({"models": ["other"], "only": ["t9"]}, f)
        done = self.ctl_run("start")
        self.assertNotIn("other", done.stderr)
        self.assertIn("m1,m2", done.stderr)

    def test_start_reads_nothing_the_manager_writes(self):
        # The run file is a link to /dev/null, which holds no model: the
        # refusal still names the run, so it does not come from the file.
        run_file = os.path.join(self.bench, "bench-run.json")
        os.remove(run_file)
        os.symlink(os.devnull, run_file)
        self.active_run("--models", "m1,m2")
        self.assertIn("m1,m2", self.ctl_run("start").stderr)


class BenchRun(Fakes):
    def setUp(self):
        super().setUp()
        self.bench = os.path.join(self.dir, "bench")
        self.results = os.path.join(self.bench, "results")
        os.makedirs(self.results)
        self.harness = os.path.join(self.dir, "harness.py")
        write(self.harness, FAKE_HARNESS)
        self.out = os.path.join(self.dir, "harness-out.json")
        self.keyfile = os.path.join(self.dir, "kilo-key")
        write(self.keyfile, KEY + "\n", 0o600)
        self.env.update({"BENCH_DIR": self.bench, "BENCH_PYTHON": sys.executable,
                         "BENCH_HARNESS": self.harness, "BENCH_KILO": "/fake/kilo",
                         "BENCH_KEY_FILE": self.keyfile, "FAKE_HARNESS_OUT": self.out})
        self.run_file = {"runner": "kilo", "models": ["kilo/m", "ollama/o"],
                         "only": ["t1"], "repo": "r", "ollama_url": "http://c:1/v1",
                         "ollama_host": "http://h:1", "min_free_gib": 20}

    def start(self, run_file=None):
        write(os.path.join(self.bench, "bench-run.json"),
              json.dumps(self.run_file if run_file is None else run_file))
        return subprocess.run([os.path.join(FILES, "bench-run")], env=self.env,
                              capture_output=True, text=True)

    def harness_got(self):
        with open(self.out) as f:
            return json.load(f)

    def test_it_runs_the_harness_with_the_run_files_arguments(self):
        self.assertEqual(self.start().returncode, 0)
        argv = self.harness_got()["argv"]
        results = os.path.join(self.results, "results.jsonl")
        expected = {"--binary": "/fake/kilo", "--runner": "kilo", "--models": "kilo/m,ollama/o",
                    "--results": results, "--min-free-gib": "20", "--only": "t1",
                    "--repo": "r", "--ollama-url": "http://c:1/v1",
                    "--ollama-host": "http://h:1"}
        self.assertEqual(dict(zip(argv[::2], argv[1::2])), expected)

    def test_the_key_reaches_the_harness_by_its_environment_and_by_no_argument(self):
        self.assertEqual(self.start().returncode, 0)
        got = self.harness_got()
        self.assertEqual(got["key"], KEY)
        self.assertFalse([a for a in got["argv"] if KEY in a])

    def test_a_key_file_without_a_newline_gives_the_key_too(self):
        write(self.keyfile, KEY, 0o600)
        self.assertEqual(self.start().returncode, 0)
        self.assertEqual(self.harness_got()["key"], KEY)

    def refuses_key_file(self, make):
        make()
        done = self.start()
        self.assertNotEqual(done.returncode, 0)
        self.assertFalse(os.path.exists(self.out))
        self.assertIn(self.keyfile, done.stderr)
        self.assertNotIn("Traceback", done.stderr)
        self.assertNotIn(KEY, done.stderr)

    def test_it_stops_at_start_on_a_key_file_that_is_empty(self):
        self.refuses_key_file(lambda: write(self.keyfile, "\n", 0o600))

    def test_it_stops_at_start_on_a_key_file_others_can_read(self):
        self.refuses_key_file(lambda: os.chmod(self.keyfile, 0o640))

    def test_it_stops_at_start_on_a_key_file_that_is_a_link(self):
        def make():
            real = self.keyfile + ".real"
            os.rename(self.keyfile, real)
            os.symlink(real, self.keyfile)
        self.refuses_key_file(make)

    def test_it_stops_at_start_on_a_key_file_of_several_lines(self):
        self.refuses_key_file(lambda: write(self.keyfile, KEY + "\n" + KEY + "\n", 0o600))

    def test_it_stops_at_start_on_a_key_file_that_is_a_directory(self):
        def make():
            os.remove(self.keyfile)
            os.mkdir(self.keyfile, 0o600)
        self.refuses_key_file(make)

    def test_results_stay_under_the_bench_directory(self):
        outside = os.path.join(self.dir, "outside")
        os.mkdir(outside)
        os.symlink(outside, os.path.join(self.bench, "link"))
        for name in (outside, "../outside", "results/../../outside", "link", "link/sub", "."):
            self.assertNotEqual(self.start({**self.run_file, "results": name}).returncode, 0,
                                name)
        self.assertFalse(os.path.exists(self.out))

    def test_results_may_be_a_directory_under_the_bench_directory(self):
        os.makedirs(os.path.join(self.bench, "other", "deep"))
        self.assertEqual(self.start({**self.run_file, "results": "other/deep"}).returncode, 0)
        argv = self.harness_got()["argv"]
        self.assertEqual(argv[argv.index("--results") + 1],
                         os.path.join(self.bench, "other", "deep", "results.jsonl"))

    def test_a_command_the_harness_leaves_running_does_not_hold_the_lock(self):
        # The harness starts its commands with Python's subprocess, as this one
        # does: it passes no descriptor but the standard three.
        pidfile = os.path.join(self.dir, "pid")
        write(self.harness, "import subprocess\n"
                            "d = subprocess.DEVNULL\n"
                            "p = subprocess.Popen(['sleep', '30'], stdout=d, stderr=d)\n"
                            f"open({pidfile!r}, 'w').write(str(p.pid))\n")
        self.assertEqual(self.start().returncode, 0)
        with open(pidfile) as f:
            child = int(f.read())
        self.addCleanup(os.kill, child, 9)
        with open(os.path.join(self.results, ".lock"), "w") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)

    def test_it_refuses_a_run_file_naming_claude_code(self):
        self.assertNotEqual(self.start({**self.run_file, "runner": "claude-code"}).returncode, 0)
        self.assertFalse(os.path.exists(self.out))

    def test_it_refuses_a_run_file_with_a_key_it_does_not_know(self):
        self.assertNotEqual(self.start({**self.run_file, "min_free": 20}).returncode, 0)
        self.assertFalse(os.path.exists(self.out))

    def test_it_refuses_a_floor_of_free_space_that_is_not_a_number_of_gib(self):
        # json.dump writes NaN and Infinity, which Python's parser reads back.
        for floor in (float("nan"), float("inf"), 0, -1, True, "20"):
            self.assertNotEqual(self.start({**self.run_file, "min_free_gib": floor}).returncode,
                                0, floor)
        self.assertFalse(os.path.exists(self.out))

    def test_it_refuses_a_run_file_without_a_floor_of_free_space(self):
        del self.run_file["min_free_gib"]
        self.assertNotEqual(self.start().returncode, 0)
        self.assertFalse(os.path.exists(self.out))

    def test_it_stops_at_start_when_a_gateway_model_has_no_key_file(self):
        os.remove(self.keyfile)
        self.assertNotEqual(self.start().returncode, 0)
        self.assertFalse(os.path.exists(self.out))

    def test_models_of_ollama_alone_need_no_key_file(self):
        os.remove(self.keyfile)
        self.assertEqual(self.start({**self.run_file, "models": ["ollama/o"]}).returncode, 0)
        self.assertIsNone(self.harness_got()["key"])

    def test_a_second_run_cannot_start_beside_the_first(self):
        with open(os.path.join(self.results, ".lock"), "w") as held:
            fcntl.flock(held, fcntl.LOCK_EX)
            self.assertNotEqual(self.start().returncode, 0)
        self.assertFalse(os.path.exists(self.out))


if __name__ == "__main__":
    unittest.main()
