from pathlib import Path
import importlib.util
import tempfile
import unittest

spec=importlib.util.spec_from_file_location('lca_install',Path(__file__).resolve().parents[1]/'install.py')
installer=importlib.util.module_from_spec(spec);spec.loader.exec_module(installer)


class InstallerTests(unittest.TestCase):
    def test_upgrade_preserves_previous_files_and_translation(self):
        with tempfile.TemporaryDirectory() as tmp:
            target=Path(tmp)/'plug-ins'
            destination,backup=installer.install(target)
            self.assertIsNone(backup)
            self.assertTrue((destination/'locale/ja/LC_MESSAGES/lazily-color-adjust.mo').is_file())
            (destination/'personal-note.txt').write_text('Keep this custom file')
            (destination/'lca_core.py').write_text('previous version')
            with self.assertRaises(ValueError):
                installer.install(target)
            self.assertEqual((destination/'lca_core.py').read_text(),'previous version')
            destination,backup=installer.install(target,True)
            self.assertEqual((backup/'personal-note.txt').read_text(),'Keep this custom file')
            self.assertEqual((backup/'lca_core.py').read_text(),'previous version')
            self.assertTrue((destination/'lca_i18n.py').is_file())
            self.assertIn('transform_rgb',(destination/'lca_core.py').read_text())
            self.assertTrue((destination/'lazily-color-adjust.py').stat().st_mode & 0o100)

    def test_unknown_folder_and_symbolic_link_are_not_replaced(self):
        with tempfile.TemporaryDirectory() as tmp:
            target=Path(tmp)/'plug-ins';target.mkdir()
            destination=target/'lazily-color-adjust';destination.mkdir()
            (destination/'important.txt').write_text('keep')
            with self.assertRaises(ValueError):installer.install(target,True)
            self.assertEqual((destination/'important.txt').read_text(),'keep')
            (destination/'important.txt').unlink();destination.rmdir()
            real=Path(tmp)/'real';real.mkdir();destination.symlink_to(real)
            with self.assertRaises(ValueError):installer.install(target,True)
            self.assertTrue(real.exists())


if __name__=='__main__':unittest.main(verbosity=2)
