"""Regression tests for the standalone nesC source checker."""
from pathlib import Path
import tempfile
import unittest

from tools.nesc_syntax_validator import validate_nesc_file


class SyntaxValidatorTests(unittest.TestCase):
    def diagnostic(self, source):
        with tempfile.TemporaryDirectory() as tmp:
            component = Path(tmp) / "Sample.nc"
            component.write_text(source, encoding="utf-8")
            return validate_nesc_file(component)

    def test_comments_and_literals_do_not_add_structural_braces(self):
        self.assertEqual(self.diagnostic(
            'module Sample { provides interface Boot; }\n'
            'implementation {\n'
            '  // A description with a literal { character\n'
            '  /* Another description with an opening { */\n'
            "  char marker = '}';\n"
            '  const char *text = "{ // not a comment }";\n'
            '}\n'
        ), [])

    def test_comments_cannot_hide_a_missing_closing_brace(self):
        errors = self.diagnostic(
            "module Sample { provides interface Boot; }\n"
            "implementation {\n"
            "  // Missing brace should not be repaired by this comment: }\n"
        )
        self.assertTrue(any("Unbalanced curly braces" in error for error in errors), errors)


    def test_comments_do_not_supply_missing_module_keywords(self):
        errors = self.diagnostic(
            "module Sample { /* provides interface Boot; */ }\n"
            "// implementation {}\n"
        )
        self.assertIn("Module missing 'implementation' block", errors)
        self.assertIn("Module missing 'provides' or 'uses' specification", errors)

    def test_commented_module_cannot_supply_a_declaration(self):
        errors = self.diagnostic("/*\nmodule Sample { provides interface Boot; }\n*/\n")
        self.assertEqual(errors, ["File does not declare an interface, module, or configuration"])

    def test_equal_counts_do_not_hide_a_premature_closing_brace(self):
        errors = self.diagnostic(
            "module Sample { provides interface Boot; }\n"
            "implementation } {\n"
        )
        self.assertTrue(any("Closing curly brace precedes its opening" in error
                            for error in errors), errors)


if __name__ == "__main__":
    unittest.main()
