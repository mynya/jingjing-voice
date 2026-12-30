"""Offline checks. Run python -m unittest test_setup_breeze."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase, mock
import subprocess
import sys
import hashlib
import setup_breeze as sb


class SetupTests(TestCase):
    def test_tiers(self):
        for cards, expected in [
            ([], 'q4'), ([('low', 4096, False)]*2, 'q4'),
            ([('AMD', 8176, False)], 'q8'), ([('NVIDIA', 8192, True)], 'q8'),
            ([('older', 12288, False)], 'q8'), ([('RTX', 12288, True)], 'bf16')
        ]:
            self.assertEqual(sb.choose(cards), expected)

    def test_cli(self):
        for args in [['你好'], ['breeze', '你好']]:
            out = subprocess.check_output([sys.executable, '-X', 'utf8', 'speak.py', *args,
                                           '--model', 'test.gguf', '--print-cmd'],
                                          cwd=sb.ROOT, encoding='utf8')
            self.assertIn('breeze-cli test.gguf', out)
            self.assertIn('ref_jing_xie_10s.wav', out)

    def test_merge_and_corruption(self):
        with TemporaryDirectory() as tmp:
            d = Path(tmp)
            dest = d/'q4'/'test.gguf'
            for i in range(26):
                (d/f'test.gguf.part{i:02d}').write_bytes(bytes([i]))
            digest = hashlib.sha256(bytes(range(26))).hexdigest()
            with mock.patch.dict(sb.FILES, q4={'test.gguf': (26, digest)}), \
                 mock.patch.object(sys, 'argv', ['setup', '--merge', tmp, '--dir', tmp]), \
                 mock.patch.object(sb, 'detect', return_value=[]):
                sb.main()
                self.assertEqual(dest.read_bytes(), bytes(range(26)))
                dest.write_bytes(bytes(26))
                with self.assertRaises(ValueError):
                    sb.main()

    def test_github_resume(self):
        import io
        with TemporaryDirectory() as tmp:
            path = Path(tmp)/'test.gguf'
            expected = bytes(range(26))
            digest = hashlib.sha256(expected).hexdigest()
            path.with_suffix('.gguf.download').write_bytes(expected[:4])
            def fake(url, timeout):
                return io.BytesIO(bytes([int(url[-2:])]))
            with mock.patch.dict(sb.FILES, q4={'test.gguf': (26, digest)}), \
                 mock.patch.object(sb, 'PART_BYTES', 1), \
                 mock.patch.object(sb.urllib.request, 'urlopen', side_effect=fake) as http:
                sb.from_release(path)
                self.assertEqual(http.call_count, 22)
                self.assertEqual(path.read_bytes(), expected)
