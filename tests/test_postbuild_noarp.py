"""hooks/vm_postBuild.sh turns off dhcpcd's address probing. Only that block
runs here, on a file in a temporary folder: the rest of the hook changes the
system it runs on."""
import os
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

HOOK = Path(__file__).resolve().parents[1] / "hooks" / "vm_postBuild.sh"
BLOCK = re.compile(r"^if \[ -f /etc/dhcpcd\.conf \]; then\n.*?^fi\n", re.M | re.S)


@unittest.skipUnless(os.name == "posix", "needs a POSIX sh")
class NoarpTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.conf = Path(tmp.name) / "dhcpcd.conf"

    def run_block(self):
        block, = BLOCK.findall(HOOK.read_text())
        subprocess.run(["sh"], input=block.replace("/etc/dhcpcd.conf", '"$CONF"'), text=True, check=True,
                       stdout=subprocess.DEVNULL, env=dict(os.environ, CONF=str(self.conf)))

    def test_added_once(self):
        self.conf.write_text("persistent\n# noarp\n")
        for _ in range(2):
            self.run_block()
            self.assertEqual(self.conf.read_text(), "persistent\n# noarp\nnoarp\n")

    def test_image_without_dhcpcd(self):  # riscv64
        self.run_block()
        self.assertFalse(self.conf.exists())


if __name__ == "__main__":
    unittest.main()
