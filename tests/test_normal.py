import unittest
from tempfile import TemporaryDirectory
from blindstore import Volume, initialize
from blindstore.samples import OLD, NEW, NEXT, initial


class NormalBusiness(unittest.TestCase):
    def test_read_points_and_folding(self):
        with TemporaryDirectory() as root:
            initialize(root, initial())
            with Volume(root) as vol:
                p = vol.point()
                vol.record(37, NEW)
                q = vol.point()
                vol.compact()
                vol.record(37, NEXT)
                vol.compact()
                self.assertEqual(p.read(37), (OLD, 11))
                self.assertEqual(q.read(37), (NEW, 21))
                self.assertEqual(vol.point().read(37), (NEXT, 40))
                self.assertEqual(vol.point().read(91), (OLD, 11))
            initialize(root, initial())
            with Volume(root) as vol:
                self.assertEqual(vol.point().read(37), (NEXT, 40))

    def test_pending_records_survive_mount(self):
        with TemporaryDirectory() as root:
            initialize(root, initial())
            with Volume(root) as vol:
                vol.record(255, NEW)
                vol.record(255, OLD)
                vol.record(0, NEXT)
                vol.compact()
            with Volume(root) as vol:
                self.assertEqual(vol.point().read(255), (OLD, 11))
                self.assertEqual(vol.point().read(0), (NEXT, 40))
                vol.compact()
            with Volume(root) as vol:
                self.assertEqual(vol.point().read(255), (OLD, 11))


if __name__ == '__main__':
    unittest.main()
