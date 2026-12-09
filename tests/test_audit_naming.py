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
    def test_self_dogfooding_has_zero_defects_or_candidates(self) -> None:
        proc = run_auditor(REPO_ROOT, "--fail-on-structural")
        self.assertEqual(proc.returncode, 0, msg=proc.stderr or proc.stdout)
        findings = json.loads(proc.stdout)
        self.assertEqual(findings, [])

    def test_valid_polyglot_conventions_and_exemptions(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / ".namingignore").write_text("legacy/*\n", encoding="utf-8")
            (root / "legacy").mkdir()
            (root / "legacy" / "utils.ts").write_text("export const x = 1;\n", encoding="utf-8")

            # Valid TS: kebab-case, dot-role, PascalCase type, prose summary function,
            # nested callback parens with `id`, comments & template strings
            (root / "src").mkdir()
            (root / "src" / "auth.store.ts").write_text(
                "/* export interface FakeData { disableCache: boolean; timeout: number } */\n"
                "export const promptText = `export interface IgnoredInfo { timeout: number }`;\n"
                "export const useAuthStore = () => {};\n",
                encoding="utf-8",
            )
            (root / "src" / "SearchMatch.ts").write_text(
                "export interface SearchMatch { query: string }\n"
                "export function editMediaSummary(text: string) { return text; }\n",
                encoding="utf-8",
            )
            (root / "src" / "relation-repository.ts").write_text(
                "export function collectShortcuts(\n"
                "  relationId: string,\n"
                "  getEffective: (id: string) => string,\n"
                ") { return getEffective(relationId); }\n",
                encoding="utf-8",
            )

            # Valid Vue SFC with <template> containing bool attributes (must not be scanned)
            (root / "src" / "ArtifactPicker.vue").write_text(
                "<template><div :hideTitle=\"false\" :disableCache=\"false\" /></template>\n"
                "<script setup lang=\"ts\">\n"
                "defineProps<{ titleVisible?: boolean }>();\n"
                "</script>\n",
                encoding="utf-8",
            )

            # Framework route files
            (root / "app" / "users" / "[id]").mkdir(parents=True)
            (root / "app" / "users" / "[id]" / "page.tsx").write_text(
                "export default function Page() {}\n", encoding="utf-8"
            )

            # Valid Rust: pub(super) internal helpers, external trait impl, inline #[cfg(test)] mod tests
            (root / "crates" / "billing").mkdir(parents=True)
            (root / "crates" / "billing" / "reconciliation.rs").write_text(
                "pub(crate) fn from_id(id: &str) -> &str { id }\n"
                "pub(super) fn settle_and_log(id: i64) -> i64 { id }\n"
                "impl ExternalClient for BillingClient {\n"
                "    fn post(&self, max_size: usize) -> usize { max_size }\n"
                "}\n"
                "#[cfg(test)]\n"
                "mod tests {\n"
                "    pub struct FakeData { pub disable_cache: bool, pub timeout: u64 }\n"
                "    pub fn check_and_install(id: &str) {}\n"
                "}\n",
                encoding="utf-8",
            )

            # Valid Python: AST keyword-only booleans, private helper, docstrings
            (root / "py_pkg").mkdir()
            (root / "py_pkg" / "retry_policy.py").write_text(
                '"""export interface FakeData { timeout: number }"""\n'
                "def calculate_backoff_ms(attempt_count: int, *, jitter_enabled: bool = True, strict: bool = False) -> int:\n"
                "    return attempt_count * 100\n",
                encoding="utf-8",
            )

            proc = run_auditor(root, "--fail-on-structural")
            self.assertEqual(proc.returncode, 0, msg=proc.stdout)
            findings = json.loads(proc.stdout)
            self.assertEqual(findings, [])

    def test_detects_structural_and_semantic_defects_across_languages(self) -> None:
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
                "  force: boolean,\n"
                "  silent: boolean,\n"
                ") {}\n",
                encoding="utf-8",
            )

            # Rust private #[tauri::command] is still a public IPC boundary
            (root / "crates" / "ipc").mkdir(parents=True)
            (root / "crates" / "ipc" / "commands.rs").write_text(
                "#[tauri::command]\n"
                "async fn archive_and_notify(id: String) {}\n",
                encoding="utf-8",
            )

            # Python AST boundary detection (class suffix + positional bools + untyped numeric)
            (root / "py_service").mkdir()
            (root / "py_service" / "client.py").write_text(
                "class SyncManager:\n"
                "    pass\n"
                "def run_sync(workspace_id: str, force: bool, dry_run: bool, timeout: int) -> None:\n"
                "    pass\n",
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
            self.assertIn("multi-positional-booleans", rule_ids)

            # Verify Tauri private command was detected as boundary
            tauri_rules = {
                f["rule_id"] for f in findings if f["path"].endswith("commands.rs")
            }
            self.assertIn("compound-verb-intent", tauri_rules)
            self.assertIn("bare-id-param", tauri_rules)

            # Verify Python AST detections
            py_rules = {
                f["rule_id"] for f in findings if f["path"].endswith("client.py")
            }
            self.assertIn("vague-exported-suffix", py_rules)
            self.assertIn("multi-positional-booleans", py_rules)
            self.assertIn("untyped-numeric-unit", py_rules)

    def test_lexical_edge_cases_preserve_exports_and_line_numbers(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)

            # TS regex literals containing quotes/backticks and TSX closing tags must not eat exports
            (root / "src").mkdir()
            (root / "src" / "parser.ts").write_text(
                "const FENCE_RE = /^(`{3,}|~{3,})/u;\n"
                "const QUOTE_RE = /[^\"'`]+/giu;\n"
                "const ratio = 100 / 2;\n"
                "export interface SyncData { timeout: number }\n",
                encoding="utf-8",
            )
            (root / "src" / "Panel.tsx").write_text(
                "export function PanelView(onClick: () => void) {\n"
                "  return <div><button onClick={onClick} /></div>;\n"
                "}\n"
                "export interface PanelData { label: string }\n",
                encoding="utf-8",
            )

            # Rust string literals with backslash-newline continuations must preserve exact line numbers
            (root / "crates").mkdir()
            (root / "crates" / "prompt.rs").write_text(
                'const RULES: &str = "\\\n'
                'line one\\\n'
                'line two";\n'
                "\n"
                "pub struct PromptData {\n"
                "    pub timeout: u64,\n"
                "}\n",
                encoding="utf-8",
            )

            proc = run_auditor(root)
            self.assertEqual(proc.returncode, 0, msg=proc.stderr or proc.stdout)
            findings = json.loads(proc.stdout)

            by_file = {}
            for finding in findings:
                by_file.setdefault(Path(finding["path"]).name, []).append(
                    (finding["rule_id"], finding["line"])
                )

            self.assertIn(("vague-exported-suffix", 4), by_file.get("parser.ts", []))
            self.assertIn(("untyped-numeric-unit", 4), by_file.get("parser.ts", []))
            self.assertIn(("vague-exported-suffix", 4), by_file.get("Panel.tsx", []))
            self.assertIn(("vague-exported-suffix", 5), by_file.get("prompt.rs", []))
            self.assertIn(("untyped-numeric-unit", 6), by_file.get("prompt.rs", []))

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
