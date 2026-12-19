import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))

from buck.slash import parse_slash


class SlashCorpusTests(unittest.TestCase):
    def test_corpus(self):
        root = Path(__file__).with_name("slash-cases")
        cases = sorted(root.glob("[0-9]*.json"))
        self.assertEqual(len(cases), 500)
        for case in cases:
            fixture = json.loads(case.read_text())
            command, arguments = parse_slash(fixture["input"])
            self.assertEqual(command, fixture["command"])
            self.assertEqual(arguments, fixture["arguments"])


if __name__ == "__main__":
    unittest.main()
