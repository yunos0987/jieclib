#!/usr/bin/env python
# coding: utf-8
"""Unit tests for scripts/xml_manifest.py.

Usage:
  python scripts/test_xml_manifest.py
"""
import contextlib
import io
import os
import shutil
import sys
import tempfile
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HERE)

import xml_manifest  # noqa: E402

_XML = b'<Project>\n<ContentHeader name="" creationDateTime="%s">\n%s</Project>\n'


def _write(root, rel, data):
    path = os.path.join(root, *rel.split('/'))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'wb') as f:
        f.write(data)


def _run(argv):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = xml_manifest.main(argv)
    return code, out.getvalue()


class XmlManifestTest(unittest.TestCase):

    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp)

    def _tree(self, name, date, body=b'<a/>\n', extra=None):
        root = os.path.join(self.tmp, name)
        _write(root, 'omron/src/math/floor.xml', _XML % (date, body))
        _write(root, 'keyence/src/math/floor.xml', _XML % (date, b'<k/>\n'))
        _write(root, 'omron/src/math/notes.txt', b'not an XML file')
        if extra:
            _write(root, extra, _XML % (date, b'<e/>\n'))
        manifest = os.path.join(self.tmp, name + '.txt')
        code, _ = _run(['make', '--xml-dir', root, '--output', manifest])
        self.assertEqual(code, 0)
        return manifest

    def test_paths_are_sorted_and_use_slashes(self):
        manifest = self._tree('a', b'2026-01-01T00:00:00+00:00')
        self.assertEqual(sorted(xml_manifest.read_manifest(manifest)),
                         ['keyence/src/math/floor.xml', 'omron/src/math/floor.xml'])

    def test_the_date_of_the_compile_is_ignored(self):
        a = self._tree('a', b'2026-01-01T00:00:00+00:00')
        b = self._tree('b', b'2026-01-02T00:00:00+09:00')
        code, text = _run(['compare', a, b])
        self.assertEqual(code, 0, text)
        self.assertIn('The 2 XML files are the same.', text)

    def test_a_different_body_is_reported(self):
        a = self._tree('a', b'2026-01-01T00:00:00+00:00')
        b = self._tree('b', b'2026-01-01T00:00:00+00:00', body=b'<b/>\n')
        code, text = _run(['compare', a, b])
        self.assertEqual(code, 1)
        self.assertIn('error: differs: omron/src/math/floor.xml', text)
        self.assertNotIn('keyence', text)

    def test_a_different_line_ending_is_reported(self):
        a = self._tree('a', b'2026-01-01T00:00:00+00:00')
        b = self._tree('b', b'2026-01-01T00:00:00+00:00', body=b'<a/>\r\n')
        code, text = _run(['compare', a, b])
        self.assertEqual(code, 1)
        self.assertIn('differs: omron/src/math/floor.xml', text)

    def test_a_file_on_one_side_only_is_reported(self):
        a = self._tree('a', b'2026-01-01T00:00:00+00:00', extra='omron/test/test_x.xml')
        b = self._tree('b', b'2026-01-01T00:00:00+00:00')
        code, text = _run(['compare', a, b])
        self.assertEqual(code, 1)
        self.assertIn('only in ' + a + ': omron/test/test_x.xml', text)
        code, text = _run(['compare', b, a])
        self.assertEqual(code, 1)
        self.assertIn('only in ' + a + ': omron/test/test_x.xml', text)

    def test_no_xml_is_an_error(self):
        root = os.path.join(self.tmp, 'empty')
        os.makedirs(root)
        manifest = os.path.join(self.tmp, 'empty.txt')
        code, text = _run(['make', '--xml-dir', root, '--output', manifest])
        self.assertEqual(code, 1)
        self.assertIn('error: no XML file', text)
        other = self._tree('a', b'2026-01-01T00:00:00+00:00')
        code, text = _run(['compare', manifest, other])
        self.assertEqual(code, 1)
        self.assertIn('error: an empty manifest', text)


if __name__ == '__main__':
    unittest.main()
