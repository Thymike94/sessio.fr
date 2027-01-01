"""Contrôle hors ligne du fichier public proposé par Google Play."""
import json
from pathlib import Path
from unittest import TestCase, main

ROOT = Path(__file__).resolve().parents[1]
CERTIFICATES = {
    "14:BC:E6:FA:4F:C2:E6:3C:13:5C:CA:24:D5:D0:04:00:F3:F4:72:3F:13:2C:28:DE:D1:14:E0:4F:D2:02:E7:DD",
    "C6:00:B9:28:71:CD:49:86:48:9F:FC:86:C3:26:5A:BD:92:40:89:D1:AB:62:28:38:04:A8:3D:23:53:DC:1B:10",
    "76:BE:D1:43:8A:7F:C6:BE:E3:DC:7C:AF:DF:9C:6D:54:41:08:F9:E6:1F:EC:6B:B3:5E:19:C4:86:6D:E0:6C:93",
}


class AndroidLinks(TestCase):
    def test_sessio(self):
        statements = json.loads((ROOT / ".well-known/assetlinks.json").read_bytes())
        self.assertEqual(len(statements), 1)
        self.assertEqual(statements[0]["relation"], ["delegate_permission/common.handle_all_urls"])
        target = statements[0]["target"]
        self.assertEqual(target["namespace"], "android_app")
        self.assertEqual(target["package_name"], "com.tymike94.sessio")
        self.assertCountEqual(target["sha256_cert_fingerprints"], CERTIFICATES)


if __name__ == "__main__":
    main()
