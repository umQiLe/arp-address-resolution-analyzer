"""Exercise the Tk interface with fixtures only. Requires a desktop display."""

import sys
import threading
import time
import tkinter as tk
import unittest
from unittest.mock import patch

import network_recon as app


class InputTests(unittest.TestCase):
    def test_import_has_no_side_effects(self):
        self.assertIsNone(tk._default_root)
        self.assertNotIn("scapy.all", sys.modules)

    def test_invalid_scope(self):
        for case in (("", ""), ("192.0.2.0", ""), ("invalid", "24"), ("::", "32"),
                     ("192.0.2.1", "24"), ("192.0.2.0", "-1"), ("192.0.2.0", "33"),
                     ("192.0.2.0", "2.4"), ("192.0.2.0", "²")):
            with self.subTest(case=case), self.assertRaises(ValueError):
                app.network_input(*case)


class ViewerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = tk.Tk()
        cls.root.withdraw()
        cls.addClassCleanup(cls.root.destroy)

    def setUp(self):
        self.scan = self.enterContext(patch.object(app, "scan_network", return_value=[]))
        self.confirm = self.enterContext(patch.object(app.messagebox, "askyesno", return_value=False))
        self.window = tk.Toplevel(self.root)
        self.window.withdraw()
        self.addCleanup(self.window.destroy)

    def finish(self, viewer):
        deadline = time.monotonic() + 3
        while viewer.poll_id is not None:
            self.assertLess(time.monotonic(), deadline, "UI did not return to idle")
            self.root.update()
            time.sleep(0.005)
        self.assertTrue(viewer.action.instate(["!disabled"]))

    def test_examples_replace_previous_results_and_recover(self):
        viewer = app.DeviceViewer(self.window)
        self.assertIn("Offline demo", self.window.title())
        for scenario in ("Two devices", "No devices", "Two devices",
                         "Simulated error", "Two devices"):
            viewer.example.set(scenario)
            viewer.action.invoke()
            self.assertEqual(viewer.results.get("1.0", "end-1c"), "")
            self.finish(viewer)
            content = viewer.results.get("1.0", "end-1c")
            self.assertEqual(viewer.results["state"], "disabled")
            self.assertTrue(viewer.example.instate(["readonly", "!disabled"]))
            if scenario == "Two devices":
                self.assertIn("2 devices", viewer.status.get())
                self.assertEqual(len(content.splitlines()), 3)
                self.assertIn("192.0.2.10", content)
                self.assertIn("02:00:00:00:00:20", content)
            else:
                self.assertEqual(content, "")
                expected = "no devices" if scenario == "No devices" else "Simulated failure"
                self.assertIn(expected, viewer.status.get())
        self.scan.assert_not_called()
        self.confirm.assert_not_called()
        self.assertNotIn("scapy.all", sys.modules)

    def test_changing_example_immediately_clears_old_rows(self):
        viewer = app.DeviceViewer(self.window)
        viewer.action.invoke()
        self.finish(viewer)
        self.assertIn("192.0.2.10", viewer.results.get("1.0", "end"))
        viewer.example.current(1)
        self.assertEqual(viewer.results.get("1.0", "end-1c"), "")
        self.assertEqual(viewer.status.get(), viewer.prompt)

    def test_busy_window_closes_before_worker_returns(self):
        release = threading.Event()

        def delayed(_):
            release.wait(3)
            return []

        with patch.object(app, "sample_devices", side_effect=delayed) as sample:
            viewer = app.DeviceViewer(self.window)
            viewer.action.invoke()
            try:
                viewer.action.invoke()
                viewer.start()
                self.assertTrue(viewer.example.instate(["disabled"]))
                pending = viewer.poll_id
                self.assertIn(pending, self.root.tk.call("after", "info"))
                viewer.close()
                self.assertNotIn(pending, self.root.tk.call("after", "info"))
            finally:
                release.set()
            self.assertEqual(viewer.replies.get(timeout=3), ([], None))
            self.root.update()
            sample.assert_called_once()
            self.scan.assert_not_called()

    def test_oversized_range_is_blocked_before_confirmation(self):
        viewer = app.DeviceViewer(self.window, live=True)
        viewer.address.insert(0, "192.0.2.0")
        viewer.bits.insert(0, "23")
        viewer.action.invoke()
        self.assertIn("limit is 256", viewer.status.get())
        self.assertIsNone(viewer.poll_id)
        self.confirm.assert_not_called()
        self.scan.assert_not_called()

    def test_invalid_or_declined_input_never_starts_worker(self):
        viewer = app.DeviceViewer(self.window, live=True)
        viewer.action.invoke()
        self.confirm.assert_not_called()
        self.assertIn("Enter both", viewer.status.get())
        viewer.address.insert(0, " 192.0.2.0 ")
        viewer.bits.insert(0, "24")
        viewer.action.invoke()
        self.assertIn("192.0.2.0/24", self.confirm.call_args.args[1])
        self.assertIn("256 addresses", self.confirm.call_args.args[1])
        self.assertEqual(self.confirm.call_args.kwargs["default"], "no")
        self.assertIn("Cancelled", viewer.status.get())
        self.assertIsNone(viewer.poll_id)
        self.scan.assert_not_called()

    def test_mocked_failure_clears_previous_results(self):
        viewer = app.DeviceViewer(self.window, live=True)
        viewer.address.insert(0, "192.0.2.0")
        viewer.bits.insert(0, "24")
        self.confirm.return_value = True
        self.scan.side_effect = [app.sample_devices("Two devices"), ImportError(), OSError()]
        for status in ("2 devices", "unavailable", "failed"):
            viewer.action.invoke()
            self.finish(viewer)
            self.assertIn(status, viewer.status.get())
            if status != "2 devices":
                self.assertEqual(viewer.results.get("1.0", "end-1c"), "")
        self.assertEqual(self.confirm.call_count, 3)
        self.assertNotIn("scapy.all", sys.modules)

    def test_worker_start_failure_restores_controls(self):
        viewer = app.DeviceViewer(self.window)
        with patch.object(threading.Thread, "start", side_effect=RuntimeError):
            viewer.action.invoke()
        self.assertTrue(viewer.action.instate(["!disabled"]))
        self.assertIsNone(viewer.poll_id)
        self.assertIn("Unable to start", viewer.status.get())


if __name__ == "__main__":
    unittest.main()
