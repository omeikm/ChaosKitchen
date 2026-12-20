import tempfile
import unittest
from pathlib import Path

from services.gai_log import GAILog


class TestGAILog(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.log_path = Path(self.directory.name) / "gai.log"
        self.gai_log = GAILog(self.log_path)

    def test_records_normalized_display_text_with_target_prefix(self):
        visible_text = self.gai_log.record(
            "顧客需求",
            "  一點\n晨光的清香  ",
        )
        self.gai_log.record("料理方法", "先將材料輕輕拌勻。")

        self.assertEqual(visible_text, "一點 晨光的清香")
        self.assertEqual(
            self.log_path.read_text(encoding="utf-8").splitlines(),
            [
                "[顧客需求] 一點 晨光的清香",
                "[料理方法] 先將材料輕輕拌勻。",
            ],
        )

    def test_rejects_empty_text_and_unknown_targets(self):
        with self.assertRaisesRegex(ValueError, "cannot be empty"):
            self.gai_log.record("評分理由", " \n ")

        with self.assertRaisesRegex(ValueError, "Unsupported GAI log target"):
            self.gai_log.record("料理名稱", "月光料理")

