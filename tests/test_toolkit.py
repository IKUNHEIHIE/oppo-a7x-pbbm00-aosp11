# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) IKUNHEIHIE and contributors
"""Only simulated devices are used. No calls to real fastboot are allowed."""
import contextlib
import io
import struct
import subprocess
import unittest
from unittest.mock import Mock, patch

import flash
import prepare

SERIAL = "DEMO0001"
FB = "simulated-fastboot"
ANSWERS = {"product": "oppo6771_18011", "unlocked": "yes", "battery-soc-ok": "yes",
           "partition-size:system": "d4000000", "partition-size:userdata": "0x1B8ABFBE00"}


class GuardTests(unittest.TestCase):
    def setUp(self):
        self.rows = SERIAL + "\t fastboot\n"
        self.answers = dict(ANSWERS)
        self.calls = []
        self.fail = None
        self.confirm = [flash.BASE, "ERASE " + SERIAL]
        self.stack = contextlib.ExitStack()
        self.addCleanup(self.stack.close)
        self.stack.enter_context(contextlib.redirect_stdout(io.StringIO()))
        self.stack.enter_context(patch("flash.subprocess.run", side_effect=self.command))
        self.verify = self.stack.enter_context(patch("flash.verify"))
        self.prompt = self.stack.enter_context(patch("builtins.input", side_effect=self.answer))
        self.terminal = self.stack.enter_context(patch("flash.sys.stdin", Mock()))
        self.terminal.isatty.return_value = True

    def answer(self, _):
        return self.confirm.pop(0)

    def command(self, argv, **kwargs):
        self.assertTrue(kwargs["check"])
        self.assertEqual(argv[0], FB)
        if list(argv[1:]) == ["devices"]:
            return Mock(stdout=self.rows)
        self.assertEqual(list(argv[1:3]), ["-s", SERIAL])
        if argv[3] == "getvar":
            key = argv[4]
            return Mock(stdout=f"{key}: {self.answers[key]}\nFinished. Total time: 0.001s\n")
        self.calls.append(tuple(argv[3:]))
        if len(self.calls) == self.fail:
            raise subprocess.CalledProcessError(1, argv)
        return Mock(returncode=0)

    def reject(self, serial=SERIAL):
        with self.assertRaises(ValueError):
            flash.run(FB, serial, True)
        self.assertEqual(self.calls, [])

    def test_check_is_read_only(self):
        flash.run(FB, SERIAL, False)
        self.prompt.assert_not_called()
        self.assertEqual(self.calls, [])

    def test_every_guard(self):
        for key in ANSWERS:
            for bad in ("no", "0x10", "?", "", ANSWERS[key] + "\n" + key + ": " + ANSWERS[key]):
                with self.subTest(key=key, value=bad):
                    self.answers = {**ANSWERS, key: bad}
                    self.reject()

    def test_transport(self):
        self.reject("????????")
        for report in ("", "OTHER fastboot", "DEMO0001 offline", self.rows * 2):
            self.rows = report
            self.reject()

    def test_confirmations(self):
        self.confirm = ["other firmware"]
        self.reject()
        self.confirm = [flash.BASE, "cancel"]
        self.reject()
        self.terminal.isatty.return_value = False
        self.reject()

    def test_image_tampering_at_confirmation(self):
        self.verify.side_effect = [None, ValueError("changed bytes")]
        self.reject()

    def test_failed_command_stops_all_later_writes(self):
        for step in (1, 2, 3):
            self.confirm = [flash.BASE, "ERASE " + SERIAL]
            self.calls = []
            self.fail = step
            with self.assertRaises(subprocess.CalledProcessError):
                flash.run(FB, SERIAL, True)
            self.assertEqual(len(self.calls), step)

    def test_success_only_writes_two_partitions(self):
        flash.run(FB, SERIAL, True)
        self.assertEqual(self.calls, [("flash", "system", str(prepare.SYSTEM)),
                                     ("erase", "userdata"),
                                     ("flash", "userdata", str(prepare.DATA))])


class DeltaTests(unittest.TestCase):
    def test_copy_insert(self):
        sink = io.BytesIO()
        plan = b"A7X1" + struct.pack("<4I", 1, 2, 0xffffffff, 1) + b"!"
        prepare.apply_delta(b"abc", plan, sink, 3)
        self.assertEqual(sink.getvalue(), b"bc!")

    def test_bad_records(self):
        for body in (b"", b"X", struct.pack("<II", 0, 0), struct.pack("<II", 2, 2),
                     struct.pack("<II", 0, 4), struct.pack("<II", 0xffffffff, 2) + b"!"):
            with self.assertRaises(ValueError):
                prepare.apply_delta(b"abc", b"A7X1"+body, io.BytesIO(), 3)

    def test_packaged_resources(self):
        prepare.check(prepare.PATCH, prepare.PATCH_ID)
        prepare.check_image(prepare.DATA, prepare.DATA_ID, 28879867)


if __name__ == "__main__":
    unittest.main()
