# -*- coding: utf-8 -*-
"""Unit & forward-compatibility tests for Tekla Downgrader engine."""

import os
import shutil
import struct
import sys
import tempfile
import unittest
from unittest import mock

_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
_SRC = os.path.join(_ROOT, "src")
if _SRC not in sys.path:
    sys.path.insert(0, _SRC)

from tekla_downgrader import __version__  # noqa: E402
from tekla_downgrader import engine as td  # noqa: E402


class TestVersionAndResolution(unittest.TestCase):
    def test_version_constant(self):
        self.assertEqual(__version__, "1.1.2")

    def test_parse_db_version(self):
        self.assertEqual(td.parse_db_version(b"Xsteel\x85 9.66 abc"), ("9.66", (9, 66)))
        self.assertEqual(td.parse_db_version(b"Xsteel\x85 9.60 abc"), ("9.60", (9, 60)))
        self.assertEqual(td.parse_db_version(b"Xsteel\x81 7.82"), ("7.82", (7, 82)))
        self.assertEqual(td.parse_db_version(b"Xsteel\x85 10.12 xyz"), ("10.12", (10, 12)))

    def test_guess_tekla_version(self):
        self.assertEqual(td.guess_tekla_version("7.82", (7, 82), 228), "Tekla 19.0")
        self.assertEqual(td.guess_tekla_version("9.60", (9, 60), 363), "Tekla 2025")
        self.assertEqual(td.guess_tekla_version("9.66", (9, 66), 372), "Tekla 2026")
        self.assertIn("2027+", td.guess_tekla_version("9.80", (9, 80), 390))
        self.assertIn("9.10", td.guess_tekla_version("9.10", (9, 10), 310))

    def test_dynamic_table_resolution_shifted_future_schema(self):
        """Simulate a future Tekla schema (v9.80) where extra tables shift all indices."""
        tables = [{'v1': 40, 'v2': 11, 'arr': (1,), 'rows': [], 'trailer': b''}]
        # Insert 15 synthetic dummy tables before real tables
        for k in range(15):
            tables.append({
                'v1': 16, 'v2': 4, 'arr': (1,), 'rows': [],
                'trailer': b'Oa\xbc\x00' + struct.pack('<I', 0x00F00000 + k),
            })
        # Append key tables at shifted arbitrary indices using permanent table_type_ids
        injected = [
            ('object', b'\x01\x00\x00\x00', 76),
            ('part', b'\x0a\x00\x00\x00', 68),
            ('part_attr', b'\x2c\x00\x00\x00', 376),
            ('bolt', b'\x6b\x00\x00\x00', 28),
            ('grid', b'\x0e\x00\x00\x00', 6288),
            ('plane', b'\x8a\x00\x00\x00', 276),
            ('grid_plane', b'\x8b\x00\x00\x00', 100),
            ('view', b'\xfb\x00\x00\x00', 1432),
            ('string', b'\x32\x00\x00\x00', 45),
            ('coordsys', b'\x03\x00\x00\x00', 40),
        ]
        expected_idx = {}
        for name, tid, v1 in injected:
            tables[-1]['trailer'] = b'Oa\xbc\x00' + tid
            expected_idx[name] = len(tables)
            tables.append({'v1': v1, 'v2': 4, 'arr': (1,), 'rows': [], 'trailer': b''})

        src_map, v19_map, _ = td.resolve_source_tables(tables, is_xslib=False)
        for name, idx in expected_idx.items():
            self.assertEqual(src_map[name], idx, f"Failed resolving {name}")
        self.assertEqual(v19_map['object'], 209)
        self.assertEqual(v19_map['part'], 193)
        self.assertEqual(v19_map['part_attr'], 207)


class TestComponentSupportAndHelpers(unittest.TestCase):
    def test_component_support_registry(self):
        custom = {b'CustomJointA'}
        self.assertTrue(td.is_component_supported_v19(144, b'End plate', custom))
        self.assertTrue(td.is_component_supported_v19(1003, b'Stiffeners', custom))
        self.assertTrue(td.is_component_supported_v19(1022, b'Doubler plate', custom))
        self.assertTrue(td.is_component_supported_v19(80000002, b'Cold rolled sleeved', custom))
        self.assertFalse(td.is_component_supported_v19(999999, b'FutureConn', custom))
        self.assertTrue(td.is_component_supported_v19(0xFFFFFFFF, b'CustomJointA', custom))
        self.assertTrue(td.is_component_supported_v19(0xFFFFFFFF, b'Tube-Saddle+Hole', custom))
        self.assertFalse(td.is_component_supported_v19(0xFFFFFFFF, b'UnknownPlugin2027', custom))

    def test_grid_coord_parsing(self):
        self.assertEqual(td._parse_grid_coords(b'0.0 3*5000.0 4000,5\x00', False), (0.0, 19000.5, 5))
        self.assertEqual(td._parse_grid_coords(b'-700,0 0.0 6000.0\x00', True), (-700.0, 6000.0, 3))
        slot = td._normalize_grid_coord_slot(b'0,0 5000,5\x00'.ljust(32, b'\x00'))
        self.assertEqual(slot[:10], b'0.0 5000.5')

    def test_guid_upgrade(self):
        raw = b'6800c507-0002-1de4-3137-343438383039\x00\x00\x00'
        up = td._upgrade_guid_to_v19(raw)
        self.assertEqual(len(up), len(raw))
        self.assertTrue(up.startswith(b'ID6800C507-0002-1DE4-3137-343438383039\x00'))

    def test_domain_header_keeps_first_chunk_id(self):
        first_id, chunks = 1827264, [1, 2, 1]
        end_id = first_id + 32 * len(chunks)
        domains = [0] * 12
        tail = [5, len(chunks), *chunks, 0, 32, -32, 3, end_id, 0, 0, end_id - 32, 2]
        for extra in ([], [2, 0], [1, 2, 0]):
            src = [-607207236, 0, 1, 29, 3, *domains, *extra, first_id, *tail]
            out = td._normalize_domain_header(struct.pack(f'<{len(src)}i', *src))
            u = struct.unpack(f'<{len(out) // 4}i', out)
            self.assertEqual(u[3], 13)
            self.assertEqual(list(u[17:]), [first_id, *tail])

    def test_chunk_table_found_behind_list_containing_5(self):
        first_id, cnt = 9063328, 20
        end_id = first_id + 32 * cnt
        extra = [5, 9, 0]
        src = [-607207236, 0, 1, 285, 3, *[0] * 12, *extra, first_id, 5, cnt, *[1] * cnt, *[0] * cnt, 3, end_id, 0, 0]
        raw = struct.pack(f'<{len(src)}i', *src)
        self.assertEqual(td._chunk_id_range(raw), (first_id, end_id))
        self.assertEqual(td._chunk_id_range(td._normalize_domain_header(raw)), (first_id, end_id))
        self.assertIsNone(td._chunk_id_range(struct.pack('<10i', -607207236, 0, 1, 29, 1, 7, 7, 7, 7, 7)))

    def test_free_ids_stay_inside_chunk_table(self):
        gen = td._free_ids((9600, 9603), {9601})
        self.assertEqual([next(gen) for _ in range(3)], [9600, 9602, 1000])

    def test_find_primary_db1_and_guards(self):
        tmp = tempfile.mkdtemp(prefix='td_unit_')
        try:
            mdir = os.path.join(tmp, 'SampleModel')
            os.makedirs(mdir)
            with open(os.path.join(mdir, 'other.db1'), 'wb') as f:
                f.write(b'x' * 500)
            with open(os.path.join(mdir, 'SampleModel.db1'), 'wb') as f:
                f.write(b'x' * 100)
            with open(os.path.join(mdir, 'xslib.db1'), 'wb') as f:
                f.write(b'x' * 9999)
            self.assertEqual(td._find_primary_db1(mdir), 'SampleModel.db1')

            # Subdirectory recursion guard
            with self.assertRaises(ValueError):
                td.downgrade_model_folder(mdir, os.path.join(mdir, 'sub_v19'))

            # Empty/corrupt db2 guard
            bad_db2 = os.path.join(mdir, 'bad.db2')
            out_db2 = os.path.join(mdir, 'out.db2')
            with open(bad_db2, 'wb') as f:
                f.write(b'Xsteel\x85 9.66' + b'\x00' * 250)
            td.convert_db2(bad_db2, out_db2, is_xslib=False)
            self.assertEqual(td.read_gzip_or_raw(out_db2), b'Xsteel\x80 7.82')

            # Valid modern 49B GUID header .db2 -> v19 12B header with row_sz 80 -> 76
            hdr_modern = b'Xsteel\x80 9.66 17d7cf1a-2236-4de5-aebb-c3ca79267187'
            payload_prefix = b'\xa8\x96\x98\x00' + b'\x00' * 140
            row_header = struct.pack('<3I', 22, 2, 80)
            rows_80 = (b'\x04' + b'A' * 80) + (b'\x04' + b'B' * 80)
            good_db2 = os.path.join(mdir, 'good.db2')
            td.write_gzip(good_db2, hdr_modern + payload_prefix + row_header + rows_80 + b'Oa\xbc\x00')
            td.convert_db2(good_db2, out_db2, is_xslib=False)
            raw_out = td.read_gzip_or_raw(out_db2)
            self.assertTrue(raw_out.startswith(b'Xsteel\x80 7.82\xa8\x96\x98\x00'))
            self.assertEqual(struct.unpack_from('<3I', raw_out, 12 + 128), (22, 2, 76))
            self.assertEqual(len(raw_out), 12 + 128 + 12 + 2 * 77 + 4)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


class TestSafeOverwrite(unittest.TestCase):
    """An existing model in the target folder survives until the new one is complete."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix='td_unit_')
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.src = os.path.join(self.tmp, 'Src')
        self.dst = os.path.join(self.tmp, 'Old')
        for d in (self.src, self.dst, os.path.join(self.dst, 'attributes'), os.path.join(self.dst, 'drawings')):
            os.makedirs(d)
        self._write(self.src, 'Src.db1', b'corrupt' * 50)
        self._write(self.dst, 'Old.db1', b'old model')
        self._write(self.dst, 'Old.db2', b'old numbering')
        self._write(self.dst, 'notes.txt', b'mine')
        self._write(os.path.join(self.dst, 'attributes'), 'a.txt', b'old attr')
        self._write(os.path.join(self.dst, 'drawings'), 'd.dg', b'old drawing')

    @staticmethod
    def _write(folder, name, data):
        with open(os.path.join(folder, name), 'wb') as f:
            f.write(data)

    def _snapshot(self):
        found = {}
        for root, _, files in os.walk(self.dst):
            for name in files:
                path = os.path.join(root, name)
                with open(path, 'rb') as f:
                    found[os.path.relpath(path, self.dst).replace(os.sep, '/')] = f.read()
        return found

    def _staged(self):
        stage = td._new_sibling_dir(self.dst)
        self._write(stage, 'Old.db1', b'new model')
        os.makedirs(os.path.join(stage, 'attributes'))
        self._write(os.path.join(stage, 'attributes'), 'a.txt', b'new attr')
        os.makedirs(os.path.join(stage, 'drawings'))
        return stage

    def test_failed_conversion_keeps_existing_model(self):
        before = self._snapshot()
        with self.assertRaises(ValueError):
            td.downgrade_model_folder(self.src, self.dst)
        self.assertEqual(self._snapshot(), before)
        self.assertEqual(sorted(os.listdir(self.tmp)), ['Old', 'Src'])

    def test_publish_replaces_model_and_keeps_other_files(self):
        stage = self._staged()
        td._publish_staged_model(stage, self.dst)
        self.assertEqual(self._snapshot(), {
            'Old.db1': b'new model', 'attributes/a.txt': b'new attr',
            'drawings/d.dg': b'old drawing', 'notes.txt': b'mine',
        })

    def test_publish_failure_restores_existing_model(self):
        before = self._snapshot()
        stage = self._staged()
        real_rename = os.rename

        def failing_rename(a, b):
            if os.path.dirname(a) == stage and os.path.basename(a) == 'attributes':
                raise PermissionError('in use')
            real_rename(a, b)

        with mock.patch.object(td.os, 'rename', failing_rename), self.assertRaises(PermissionError):
            td._publish_staged_model(stage, self.dst)
        self.assertEqual(self._snapshot(), before)

    def test_count_drawings(self):
        self.assertEqual(td.count_drawings(self.dst), 1)
        self.assertEqual(td.count_drawings(self.src), 0)


if __name__ == '__main__':
    unittest.main()
