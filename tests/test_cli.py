from contextlib import redirect_stdout as orion_redirect_stdout
from unittest.mock import patch as orion_test_patch
import io
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from print_batch_optimizer import main

class TestPrintBatchOptimizer(unittest.TestCase):

    def setUp(self):
        self.tmp_dir = Path(tempfile.mkdtemp())
        self.parts_path = self.tmp_dir / 'parts.csv'
        self.limits_path = self.tmp_dir / 'limits.json'

    def tearDown(self):
        shutil.rmtree(self.tmp_dir)

    def run_main(self, argv):
        buf = io.StringIO()
        with orion_redirect_stdout(buf):
            try:
                main(argv)
            except SystemExit as e:
                return (e.code, buf.getvalue())
        return (0, buf.getvalue())

    def test_basic_feasible(self):
        self.parts_path.write_text('part_id,name,volume_cm3,time_min\n1,PartA,10,30\n2,PartB,15,45\n3,PartC,5,20\n', encoding='utf-8')
        self.limits_path.write_text('{"max_material_cm3":25,"max_time_min":70}', encoding='utf-8')
        code, out = self.run_main(['--parts', str(self.parts_path), '--limits', str(self.limits_path)])
        self.assertEqual(code, 0)
        self.assertIn('1', out)
        self.assertIn('PartA', out)
        self.assertIn('10', out)
        self.assertIn('30', out)
        self.assertIn('3', out)
        self.assertIn('PartC', out)
        self.assertIn('5', out)
        self.assertIn('20', out)
        self.assertIn('Total parts: 2', out)
        self.assertIn('Total material: 15.0 cm3', out)
        self.assertIn('Total time: 50.0 min', out)

    def test_infeasible(self):
        self.parts_path.write_text('part_id,name,volume_cm3,time_min\n1,PartA,30,80\n', encoding='utf-8')
        self.limits_path.write_text('{"max_material_cm3":20,"max_time_min":50}', encoding='utf-8')
        code, out = self.run_main(['--parts', str(self.parts_path), '--limits', str(self.limits_path)])
        self.assertEqual(code, 1)
        self.assertIn('Infeasible', out)

    def test_json_output(self):
        self.parts_path.write_text('part_id,name,volume_cm3,time_min\n1,PartA,10,30\n2,PartB,15,45\n3,PartC,5,20\n', encoding='utf-8')
        self.limits_path.write_text('{"max_material_cm3":25,"max_time_min":70}', encoding='utf-8')
        json_out = self.tmp_dir / 'report.json'
        code, out = self.run_main(['--parts', str(self.parts_path), '--limits', str(self.limits_path), '--json-output', str(json_out)])
        self.assertEqual(code, 0)
        self.assertTrue(json_out.exists())
        report = json.loads(json_out.read_text(encoding='utf-8'))
        self.assertIn('selected_parts', report)
        self.assertEqual(len(report['selected_parts']), 2)
        self.assertEqual(report['summary']['total_parts'], 2)
        self.assertAlmostEqual(report['summary']['total_material_cm3'], 15.0)
        self.assertAlmostEqual(report['summary']['total_time_min'], 50.0)
if __name__ == '__main__':
    unittest.main()
