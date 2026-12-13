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
            # nested callback parens with `id`, callback default `=>`, comments & template strings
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
                "  getEffective: (id: string) => string = (value) => value,\n"
                ") { return getEffective(relationId); }\n",
                encoding="utf-8",
            )
            (root / "src" / "workspace-model.ts").write_text(
                "export interface WorkspaceSnapshot { workspaceId: string }\n"
                "export function normalizeWorkspaceTitle(title: string): string { return title.trim(); }\n",
                encoding="utf-8",
            )
            (root / "src" / "WorkspaceModel.ts").write_text(
                "export interface WorkspaceBounds { widthPx: number }\n"
                "export const DEFAULT_WORKSPACE_BOUNDS: WorkspaceBounds = { widthPx: 960 };\n",
                encoding="utf-8",
            )
            (root / "src" / "workspace.model.ts").write_text(
                "export interface WorkspaceTab { tabId: string }\n"
                "export function isPinnedTab(tab: WorkspaceTab): boolean { return Boolean(tab.tabId); }\n",
                encoding="utf-8",
            )

            # Valid Vue SFC: <template> bools + commented-out <script> block must not be scanned
            (root / "src" / "ArtifactPicker.vue").write_text(
                "<!-- <script>export interface FakeData { timeout: number }</script> -->\n"
                "<template><div :hideTitle=\"false\" :disableCache=\"false\" /></template>\n"
                "<script setup lang=\"ts\">\n"
                "defineProps<{ titleVisible?: boolean }>();\n"
                "</script>\n",
                encoding="utf-8",
            )

            # Framework route files including pages/index.tsx
            (root / "app" / "users" / "[id]").mkdir(parents=True)
            (root / "app" / "users" / "[id]" / "page.tsx").write_text(
                "export default function Page() {}\n", encoding="utf-8"
            )
            (root / "pages").mkdir()
            (root / "pages" / "index.tsx").write_text(
                "export default function HomePage() {}\n", encoding="utf-8"
            )

            # Valid Rust: pub(super), nested-generic trait impl, noun-joining from_a_and_b, inline #[cfg(test)]
            (root / "crates" / "billing").mkdir(parents=True)
            (root / "crates" / "billing" / "reconciliation.rs").write_text(
                "pub(crate) fn from_id(id: &str) -> &str { id }\n"
                "pub fn from_sources_and_rendered(source_count: usize) -> usize { source_count }\n"
                "pub(super) fn settle_and_log(id: i64) -> i64 { id }\n"
                "impl<T: Into<Option<String>>> ExternalClient<Vec<T>> for BillingClient<T> {\n"
                "    fn post(&self, max_size: usize) -> usize { max_size }\n"
                "}\n"
                "#[cfg(test)]\n"
                "#[allow(clippy::unwrap_used)]\n"
                "mod tests {\n"
                '    const UNBALANCED: &str = "}}}}{";\n'
                "    pub struct FakeData { pub disable_cache: bool, pub timeout: u64 }\n"
                "    pub fn check_and_install(id: &str) {}\n"
                "}\n",
                encoding="utf-8",
            )

            # Valid Python: keyword-only booleans, local nested closures, private class methods, BDD test names
            (root / "py_pkg").mkdir()
            (root / "py_pkg" / "retry_policy.py").write_text(
                '"""export interface FakeData { timeout: number }"""\n'
                "def calculate_backoff_ms(attempt_count: int, *, jitter_enabled: bool = True, strict: bool = False) -> int:\n"
                "    def local_helper(id: str, force: bool, silent: bool) -> int:\n"
                "        timeout: int = 10\n"
                "        return timeout\n"
                "    return attempt_count * 100\n"
                "class _InternalRunner:\n"
                "    def check_and_run(self, id: str) -> None:\n"
                "        pass\n",
                encoding="utf-8",
            )
            (root / "tests").mkdir()
            (root / "tests" / "test_retry_policy.py").write_text(
                "def test_backoff_caps_delay_and_preserves_jitter() -> None:\n"
                "    pass\n",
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
            pure_type_body = (
                "// export const commentedOut = true;\n"
                "export interface TableBounds { left: number; top: number }\n"
                "export type TableAxis = 'row' | 'col';\n"
            )
            for filename in (
                "table-geometry-model.ts",
                "TableGeometryModel.ts",
                "table.model.ts",
                "table_model.ts",
                "model.ts",
                "models.ts",
            ):
                (root / "features" / "billing" / filename).write_text(
                    pure_type_body, encoding="utf-8"
                )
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

            # Rust private #[tauri::command] + multi-word snake_case compound verb
            (root / "crates" / "ipc").mkdir(parents=True)
            (root / "crates" / "ipc" / "commands.rs").write_text(
                "#[tauri::command]\n"
                "async fn save_draft_and_notify(id: String) {}\n",
                encoding="utf-8",
            )

            # Python AST boundary detection (class suffix + Optional[bool]/Optional[int] + positional bools)
            (root / "py_service").mkdir()
            (root / "py_service" / "client.py").write_text(
                "from typing import Optional\n"
                "class SyncManager:\n"
                "    connect_timeout: Optional[int] = None\n"
                "    no_retry: Optional[bool] = None\n"
                "    no_op: bool = False\n"
                "def run_sync(workspace_id: str, force: Optional[bool], dry_run: bool) -> None:\n"
                "    pass\n",
                encoding="utf-8",
            )

            proc = run_auditor(root, "--fail-on-structural")
            self.assertEqual(proc.returncode, 1)
            findings = json.loads(proc.stdout)
            rule_ids = {f["rule_id"] for f in findings}
            self.assertIn("catchall-directory", rule_ids)
            self.assertIn("no-index-barrel", rule_ids)
            self.assertIn("pure-type-model-file", rule_ids)
            self.assertIn("redundant-schema-suffix", rule_ids)
            self.assertIn("vague-exported-suffix", rule_ids)
            self.assertIn("negative-boolean", rule_ids)
            self.assertIn("compound-verb-intent", rule_ids)
            self.assertIn("bare-id-param", rule_ids)
            self.assertIn("untyped-numeric-unit", rule_ids)
            self.assertIn("multi-positional-booleans", rule_ids)

            pure_model_files = {
                Path(f["path"]).name for f in findings if f["rule_id"] == "pure-type-model-file"
            }
            self.assertEqual(
                pure_model_files,
                {
                    "table-geometry-model.ts",
                    "TableGeometryModel.ts",
                    "table.model.ts",
                    "table_model.ts",
                    "model.ts",
                    "models.ts",
                },
            )

            tauri_rules = {
                f["rule_id"] for f in findings if f["path"].endswith("commands.rs")
            }
            self.assertIn("compound-verb-intent", tauri_rules)
            self.assertIn("bare-id-param", tauri_rules)

            py_rules = {
                f["rule_id"] for f in findings if f["path"].endswith("client.py")
            }
            self.assertIn("vague-exported-suffix", py_rules)
            self.assertIn("multi-positional-booleans", py_rules)
            self.assertIn("untyped-numeric-unit", py_rules)
            self.assertIn("negative-boolean", py_rules)

    def test_lexical_and_generic_edge_cases(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)

            # TS regex literals, nested template literals with regex inside ${...}, dot-keyword division, nested generics, TSX tags
            (root / "src").mkdir()
            (root / "src" / "parser.ts").write_text(
                "const FENCE_RE = /^(`{3,}|~{3,})/u;\n"
                "const QUOTE_RE = /[^\"'`]+/giu;\n"
                "const nested = `outer ${items.map((x) => `inner-${x.replace(/\"/g, '')}`).join(',')} tail`;\n"
                "const ratio = obj.delete / 2 + 100 / 2;\n"
                "export function parseAndMap<T extends Record<string, Array<number>>>(id: string): T { return {} as T; }\n"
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

            # Rust: backslash-newline continuations, escaped single-quote char literals '\'', nested generics
            (root / "crates").mkdir()
            (root / "crates" / "prompt.rs").write_text(
                'const RULES: &str = "\\\n'
                'line one\\\n'
                'line two";\n'
                "const QUOTE: char = '\\'';\n"
                "pub fn fetch_and_parse<T: Into<Option<String>>>(id: T) -> Option<String> { id.into() }\n"
                "pub struct PromptData {\n"
                "    pub timeout: u64,\n"
                "}\n",
                encoding="utf-8",
            )

            proc = run_auditor(root)
            self.assertEqual(proc.returncode, 0, msg=proc.stderr or proc.stdout)
            findings = json.loads(proc.stdout)

            by_file: dict[str, list[tuple[str, int | None]]] = {}
            for finding in findings:
                by_file.setdefault(Path(finding["path"]).name, []).append(
                    (finding["rule_id"], finding["line"])
                )

            self.assertIn(("compound-verb-intent", 5), by_file.get("parser.ts", []))
            self.assertIn(("bare-id-param", 5), by_file.get("parser.ts", []))
            self.assertIn(("vague-exported-suffix", 6), by_file.get("parser.ts", []))
            self.assertIn(("untyped-numeric-unit", 6), by_file.get("parser.ts", []))
            self.assertIn(("vague-exported-suffix", 4), by_file.get("Panel.tsx", []))
            self.assertIn(("compound-verb-intent", 5), by_file.get("prompt.rs", []))
            self.assertIn(("bare-id-param", 5), by_file.get("prompt.rs", []))
            self.assertIn(("vague-exported-suffix", 6), by_file.get("prompt.rs", []))
            self.assertIn(("untyped-numeric-unit", 7), by_file.get("prompt.rs", []))

    def test_single_file_structural_only_and_root_namingignore_inheritance(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            subprocess.run(["git", "init", "-b", "main"], cwd=root, check=True, capture_output=True)
            (root / ".namingignore").write_text("src/generated/*\n", encoding="utf-8")
            (root / "src" / "generated").mkdir(parents=True)
            (root / "src" / "generated" / "utils.ts").write_text("export const x = 1;\n", encoding="utf-8")

            # Auditing ./src must inherit root .namingignore
            proc_sub = run_auditor(root / "src", "--fail-on-structural")
            self.assertEqual(proc_sub.returncode, 0, msg=proc_sub.stdout)
            self.assertEqual(json.loads(proc_sub.stdout), [])

            # Single-file --structural-only must filter REVIEW findings
            panel = root / "GatewaySnippetsPanel.vue"
            panel.write_text("<script setup lang=\"ts\"></script>\n", encoding="utf-8")
            self.assertEqual(len(json.loads(run_auditor(panel).stdout)), 1)
            proc_structural = run_auditor(panel, "--structural-only", "--fail-on-structural")
            self.assertEqual(proc_structural.returncode, 0)
            self.assertEqual(json.loads(proc_structural.stdout), [])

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
