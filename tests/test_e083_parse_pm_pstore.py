#!/usr/bin/env python3
# Unit tests for E-083 pstore PM parser (no device access needed).
import importlib.util
import os
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, '..', 'scripts', 'e083_parse_pm_pstore.py')
spec = importlib.util.spec_from_file_location('e083_parse_pm_pstore', SCRIPT)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


def analyze(pm_text, marker_text=None):
    pm = mod.parse_pm(pm_text)
    marker = mod.parse_marker(marker_text) if marker_text is not None else None
    return mod.classify(pm, marker), pm, marker


class TestE083Parser(unittest.TestCase):
    def test_devices_pass_returned(self):
        pm_text = '''[ 1.0] PM: suspend entry 2026-12-23 20:09:51.006532327 UTC
[ 1.1] calling  dispc+ @ 52, parent: platform
[ 1.2] call dispc+ returned 0 after 12 usecs
[ 1.3] PM: suspend of devices complete after 430.264 msecs
[ 1.4] suspend debug: Waiting for 5 second(s).
[ 1.5] PM: resume of devices complete after 32.643 msecs
[ 1.6] PM: suspend exit 2026-12-23 20:09:56.484418477 UTC
'''
        verdict, pm, _ = analyze(pm_text)
        self.assertEqual(verdict['verdict'], 'RETURNED')
        self.assertEqual(len(pm['pending']), 0)

    def test_hang_in_i2c_callback(self):
        pm_text = '''PM: suspend entry 2026-12-24 02:00:00.000000000 UTC
PM: suspend of devices complete after 430.000 msecs
calling  dispc+ @ 52, parent: platform
call dispc+ returned 0 after 10 usecs
calling  70800000.i2c+ @ 52, parent: platform
'''
        marker = 'START x\nARMED date=x uptime=1 pm_test=platform console_suspend=0 pm_print_times=1 printk=7 4 1 7\n'
        verdict, pm, _ = analyze(pm_text, marker)
        self.assertEqual(verdict['verdict'], 'HANG_IN_CALLBACK')
        self.assertEqual(verdict['candidate'], '70800000.i2c')
        self.assertEqual(len(pm['pending']), 1)

    def test_hang_before_first_callback(self):
        pm_text = 'PM: suspend entry 2026-12-24 02:00:00 UTC\n'
        marker = 'START x\nARMED date=x pm_print_times=1 console_suspend=0 printk=7 4 1 7\n'
        verdict, _, _ = analyze(pm_text, marker)
        self.assertEqual(verdict['verdict'], 'HANG_BEFORE_FIRST_CALLBACK')

    def test_hang_after_wait(self):
        pm_text = '''PM: suspend entry 2026-12-24 02:00:00 UTC
calling  70800000.i2c+ @ 52, parent: platform
call 70800000.i2c+ returned 0 after 10 usecs
suspend debug: Waiting for 5 second(s).
'''
        marker = 'START x\nARMED date=x pm_print_times=1\n'
        verdict, _, _ = analyze(pm_text, marker)
        self.assertEqual(verdict['verdict'], 'HANG_AFTER_TEST_WAIT_BEFORE_RESUME')

    def test_marker_returned_but_ring_truncated(self):
        pm_text = 'PM: suspend entry 2026-12-24 02:00:00 UTC\n'
        marker = 'START x\nARMED date=x pm_print_times=1\nRETURNED rc=0 date=x uptime=6 pm_test=platform\n'
        verdict, _, _ = analyze(pm_text, marker)
        self.assertEqual(verdict['verdict'], 'RETURNED')
        self.assertIn('truncation', verdict['reason'])

    def test_debug_disabled_warning(self):
        pm_text = 'PM: suspend entry 2026-12-24 02:00:00 UTC\n'
        marker = 'START x\nARMED date=x pm_print_times=0\n'
        verdict, _, _ = analyze(pm_text, marker)
        self.assertEqual(verdict['verdict'], 'UNKNOWN_DEBUG_DISABLED')

    def test_truncated_ring_with_pending_call(self):
        pm_text = 'calling  63100000.dsi+ @ 52, parent: platform\x00\n'
        marker = 'START x\nARMED date=x pm_print_times=1\n'
        verdict, _, _ = analyze(pm_text, marker)
        self.assertEqual(verdict['verdict'], 'HANG_IN_CALLBACK')
        self.assertEqual(verdict['candidate'], '63100000.dsi')

    def test_empty_pstore(self):
        verdict, _, _ = analyze('\n', 'START x\n')
        self.assertEqual(verdict['verdict'], 'NO_PM_EVIDENCE')

    def test_render_contains_verdict_and_events(self):
        pm_text = 'PM: suspend entry 2026-12-24 02:00:00 UTC\ncalling  dispc+ @ 52, parent: platform\n'
        text, data = mod.render('console-ramoops-0', pm_text, 'marker.txt', 'START x\nARMED date=x pm_print_times=1\n')
        self.assertIn('verdict=HANG_IN_CALLBACK', text)
        self.assertIn('candidate_device=dispc', text)
        self.assertEqual(data['verdict']['verdict'], 'HANG_IN_CALLBACK')


if __name__ == '__main__':
    unittest.main(verbosity=2)
