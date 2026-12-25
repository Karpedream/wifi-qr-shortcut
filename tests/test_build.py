import plistlib
import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1] / "src"))
import build


def walk(value):
    if isinstance(value, dict):
        yield value
        for child in value.values():
            yield from walk(child)
    elif isinstance(value, list):
        for child in value:
            yield from walk(child)


class BuildTest(unittest.TestCase):
    language = "en"

    def setUp(self):
        self.actions = build.build_actions(self.language)

    def test_round_trips_and_is_reproducible(self):
        workflow = build.build_workflow(self.language)
        self.assertEqual(plistlib.loads(plistlib.dumps(workflow)), workflow)

    def test_references_point_to_earlier_actions(self):
        seen = set()
        for item in self.actions:
            params = item["WFWorkflowActionParameters"]
            for node in walk(params):
                if "OutputUUID" in node:
                    self.assertIn(node["OutputUUID"], seen)
            if "UUID" in params:
                self.assertNotIn(params["UUID"], seen)
                seen.add(params["UUID"])

    def test_conditionals_are_balanced(self):
        stack = []
        for item in self.actions:
            params = item["WFWorkflowActionParameters"]
            mode = params.get("WFControlFlowMode")
            if mode == 0:
                stack.append(params["GroupingIdentifier"])
            elif mode is not None:
                self.assertEqual(stack[-1], params["GroupingIdentifier"])
                if mode == 2:
                    stack.pop()
        self.assertEqual(stack, [])

    def test_attachment_positions(self):
        value = build.text("a\U0001f4f6", build.output("x"), "b")["Value"]
        self.assertEqual(list(value["attachmentsByRange"]), ["{3, 1}"])

    def test_escaping(self):
        # Python spells the ICU replacement "\\$1" as "\\\1".
        replacement = build.ESCAPE_REPLACE.replace("$1", r"\1")
        actual = re.sub(build.ESCAPE_FIND, replacement, r'a\b;c,d:e"f')
        self.assertEqual(actual, r'a\\b\;c\,d\:e\"f')

    def test_needs_no_script_or_clipboard_access(self):
        for item in self.actions:
            self.assertNotIn("script", item["WFWorkflowActionIdentifier"])
            self.assertNotIn("clipboard", item["WFWorkflowActionIdentifier"])

    def test_codes_are_saved_and_found_in_the_same_local_place(self):
        def params(kind):
            return [a["WFWorkflowActionParameters"] for a in self.actions
                    if a["WFWorkflowActionIdentifier"].endswith(kind)]
        found = [(p["WFFile"], p["WFGetFilePath"])
                 for p in params("documentpicker.open")]
        saved = [(p["WFFolder"], p["WFFileDestinationPath"])
                 for p in params("documentpicker.save")]
        self.assertEqual(found, saved)
        for _, path in saved:
            self.assertTrue(path["Value"]["string"].startswith("WiFi-QR Codes/"))
        self.assertEqual([f["fileLocation"]["WFFileLocationType"]
                          for f, _ in saved], ["Home", "LocalStorage"])
        self.assertNotIn("icloud", str(self.actions).lower())

    def test_only_the_qr_code_is_saved(self):
        for item in self.actions:
            if item["WFWorkflowActionIdentifier"].endswith("documentpicker.save"):
                value = item["WFWorkflowActionParameters"]["WFInput"]["Value"]
                self.assertEqual(value, build.variable("New Code"))

    def test_menu_titles_match(self):
        steps = [a["WFWorkflowActionParameters"] for a in self.actions
                 if a["WFWorkflowActionIdentifier"].endswith("choosefrommenu")]
        self.assertEqual(steps[0]["WFMenuItems"],
                         [p["WFMenuItemTitle"] for p in steps[1:-1]])

    def test_languages_have_the_same_messages(self):
        english, other = build.MESSAGES["en"], build.MESSAGES[self.language]
        self.assertEqual(english.keys(), other.keys())
        for key, message in english.items():
            self.assertTrue(other[key])
            self.assertEqual(message.count("{network}"),
                             other[key].count("{network}"), key)

    def test_languages_share_saved_codes(self):
        def files(language):
            return [a for a in build.build_actions(language)
                    if "documentpicker" in a["WFWorkflowActionIdentifier"]]
        self.assertEqual(files("en"), files(self.language))


class SpanishBuildTest(BuildTest):
    language = "es"

    def test_no_english_messages_remain(self):
        actions = str(self.actions)
        for message in build.MESSAGES["en"].values():
            for part in message.split("{network}"):
                self.assertNotIn(part, actions)


if __name__ == "__main__":
    unittest.main()
