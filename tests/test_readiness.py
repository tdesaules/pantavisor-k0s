import os
from pathlib import Path
import subprocess
import tempfile
import unittest


class ReadinessTests(unittest.TestCase):
    def test_signal_requires_api_node_and_successful_delivery(self):
        script = Path(__file__).resolve().parents[1] / 'services/k0s-ready'
        for failure in ('api', 'node', 'signal', ''):
            for enabled in ('0', '1'):
                with self.subTest(failure=failure, enabled=enabled), tempfile.TemporaryDirectory() as tmp:
                    directory = Path(tmp)
                    calls = directory / 'calls'
                    commands = {
                        'k0s': '#!/bin/sh\necho "k0s $*" >> "$CALLS"\ncase "$*" in *get*) test "$FAILURE" != api;; *wait*) test "$FAILURE" != node;; *) exit 2;; esac\n',
                        'curl': '#!/bin/sh\necho "curl $*" >> "$CALLS"\ntest "$FAILURE" != signal\n',
                    }
                    for name, contents in commands.items():
                        path = directory / name
                        path.write_text(contents); path.chmod(0o755)
                    env = os.environ | {'PATH': str(directory) + ':' + os.environ['PATH'],
                                        'CALLS': str(calls), 'FAILURE': failure, 'K0S_PANTAVISOR_READY': enabled}
                    result = subprocess.run(['sh', str(script), 'fixture-node'], env=env, capture_output=True)
                    text = calls.read_text()
                    expected = failure not in ('api', 'node') and not (failure == 'signal' and enabled == '1')
                    self.assertEqual(result.returncode == 0, expected)
                    self.assertEqual('curl ' in text, enabled == '1' and failure not in ('api', 'node'))
                    if 'curl ' in text:
                        self.assertIn('--unix-socket /pantavisor/pv-ctrl', text)
                        self.assertIn('http://localhost/signal', text)
