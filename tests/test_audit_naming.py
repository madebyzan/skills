import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPT_PATH = REPO_ROOT / "skills" / "naming-conventions" / "scripts" / "audit_naming.py"


def run_auditor(target: Path, *extra_args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT_PATH), str(target), "--format", "json", *extra_args],
        capture_output=True,
        text=True,
        check=False,
    )


class AuditNamingTest(unittest.TestCase):
    def test_self_dogfooding_has_zero_structural_defects(self) -> None:
        proc = run_auditor(REPO_ROOT, "--structural-only", "--fail-on-structural")
        self.assertEqual(proc.returncode, 0, msg=proc.stderr or proc.stdout)
        findings = json.loads(proc.stdout)
        self.assertEqual(findings, [])

    def test_valid_polyglot_conventions_and_namingignore(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / ".namingignore").write_text("legacy/*\n", encoding="utf-8")
            (root / "legacy").mkdir()
            (root / "legacy" / "utils.ts").write_text("export const x = 1;\n", encoding="utf-8")

            # Valid TS kebab-case, dot-role, and PascalCase single-type files
            (root / "src").mkdir()
            (root / "src" / "auth.store.ts").write_text("export const useAuthStore = () => {};\n", encoding="utf-8")
            (root / "src" / "SearchMatch.ts").write_text("export interface SearchMatch { query: string }\n", encoding="utf-8")
            (root / "src" / "relation-repository.ts").write_text(
                "export function getRelation(relationId: string) { return relationId; }\n",
                encoding="utf-8",
            )

            # Framework route files
            (root / "app" / "users" / "[id]").mkdir(parents=True)
            (root / "app" / "users" / "[id]" / "page.tsx").write_text("export default function Page() {}\n", encoding="utf-8")

            # Valid Rust & Python modules
            (root / "crates" / "billing").mkdir(parents=True)
            (root / "crates" / "billing" / "reconciliation.rs").write_text(
                "pub(crate) fn from_id(id: &str) -> &str { id }\n"
                "pub(super) fn settle(id: i64) -> i64 { id }\n",
                encoding="utf-8",
            )
            (root / "py_pkg").mkdir()
            (root / "py_pkg" / "retry_policy.py").write_text(
                "def calculate_backoff_ms(attempt_count: int) -> int:\n    return attempt_count * 100\n",
                encoding="utf-8",
            )

            proc = run_auditor(root, "--fail-on-structural")
            self.assertEqual(proc.returncode, 0, msg=proc.stdout)
            findings = json.loads(proc.stdout)
            self.assertEqual(findings, [])

    def test_detects_structural_and_semantic_defects(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "features" / "billing" / "types").mkdir(parents=True)
            (root / "features" / "billing" / "index.ts").write_text("export {};\n", encoding="utf-8")
            (root / "features" / "billing" / "schema").mkdir(parents=True)
            (root / "features" / "billing" / "schema" / "invoice-schema.ts").write_text(
                "export interface InvoiceDetail { disableCache: boolean; skipZeroRows: boolean; timeout: number }\n"
                "export interface BillingSummary { totalCents: number }\n"
                "export async function checkAndInstall(\n"
                "  id: string,\n"
                ") {}\n",
                encoding="utf-8",
            )

            proc = run_auditor(root, "--fail-on-structural")
            self.assertEqual(proc.returncode, 1)
            findings = json.loads(proc.stdout)
            rule_ids = {f["rule_id"] for f in findings}
            self.assertIn("catchall-directory", rule_ids)
            self.assertIn("no-index-barrel", rule_ids)
            self.assertIn("redundant-schema-suffix", rule_ids)
            self.assertIn("vague-exported-suffix", rule_ids)
            self.assertIn("negative-boolean", rule_ids)
            self.assertIn("compound-verb-intent", rule_ids)
            self.assertIn("bare-id-param", rule_ids)
            self.assertIn("untyped-numeric-unit", rule_ids)
            neg_msgs = [f["message"] for f in findings if f["rule_id"] == "negative-boolean"]
            self.assertTrue(any("skipZeroRows" in msg for msg in neg_msgs))
            vague_msgs = [f["message"] for f in findings if f["rule_id"] == "vague-exported-suffix"]
            self.assertTrue(any("BillingSummary" in msg for msg in vague_msgs))

    def test_base_ref_pr_diff_mode(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            subprocess.run(["git", "init", "-b", "main"], cwd=root, check=True, capture_output=True)
            subprocess.run(["git", "config", "user.email", "test@example.com"], cwd=root, check=True)
            subprocess.run(["git", "config", "user.name", "Tester"], cwd=root, check=True)

            # Pre-existing violation on main should NOT be flagged in PR diff
            (root / "legacy_utils.ts").write_text("export const a = 1;\n", encoding="utf-8")
            subprocess.run(["git", "add", "."], cwd=root, check=True)
            subprocess.run(["git", "commit", "-m", "init"], cwd=root, check=True, capture_output=True)

            subprocess.run(["git", "checkout", "-b", "feat/clean"], cwd=root, check=True, capture_output=True)
            (root / "invoice-repository.ts").write_text(
                "export function loadInvoice(invoiceId: string) { return invoiceId; }\n",
                encoding="utf-8",
            )
            subprocess.run(["git", "add", "."], cwd=root, check=True)
            subprocess.run(["git", "commit", "-m", "add clean file"], cwd=root, check=True, capture_output=True)

            proc = run_auditor(root, "--base", "main", "--fail-on-structural")
            self.assertEqual(proc.returncode, 0, msg=proc.stdout)
            self.assertEqual(json.loads(proc.stdout), [])


if __name__ == "__main__":
    unittest.main()
