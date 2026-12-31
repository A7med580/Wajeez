import os
import shutil
import tempfile
import unittest


class TempHomeCase(unittest.TestCase):
    """Every test runs against a throwaway home directory."""

    def setUp(self):
        self._old_home = os.environ.get("WAJEEZ_HOME")
        self.home = tempfile.mkdtemp(prefix="wajeez-test-")
        os.environ["WAJEEZ_HOME"] = self.home

    def tearDown(self):
        if self._old_home is None:
            os.environ.pop("WAJEEZ_HOME", None)
        else:
            os.environ["WAJEEZ_HOME"] = self._old_home
        shutil.rmtree(self.home, ignore_errors=True)
