"""Automated academic integrity & advanced viva edge-case tests for FoundGrid."""

from __future__ import annotations

import ast
from pathlib import Path

from core_dsa.bst import ReportIDBST
from core_dsa.circular_linked_list import PriorityAlertTicker
from core_dsa.models import FoundItemReport

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def _make_report(report_id: int) -> FoundItemReport:
    return FoundItemReport(
        report_id=report_id,
        title=f"Edge Item #{report_id}",
        category="Passport / ID",
        venue_id="V01",
        venue_name="University Campus Gate",
        date_found="2026-12-06 10:00",
        priority_score=95,
        is_high_priority=True,
    )


def test_core_dsa_zero_forbidden_shortcuts_or_ui_imports() -> None:
    """Prove via AST scan that core_dsa/ uses zero Streamlit imports or built-in DSA shortcuts."""
    forbidden_modules = {"streamlit", "networkx", "bisect", "heapq", "deque"}
    violations: list[str] = []

    for py_file in sorted((PROJECT_ROOT / "core_dsa").glob("*.py")):
        tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    if alias.name.split(".")[0] in forbidden_modules:
                        violations.append(f"{py_file.name}: forbidden import '{alias.name}'")
            elif isinstance(node, ast.ImportFrom):
                mod_root = (node.module or "").split(".")[0]
                if mod_root in forbidden_modules:
                    violations.append(f"{py_file.name}: forbidden from-import '{node.module}'")
                for alias in node.names:
                    if alias.name in forbidden_modules:
                        violations.append(f"{py_file.name}: forbidden imported symbol '{alias.name}'")
            elif isinstance(node, ast.Call):
                if isinstance(node.func, ast.Name) and node.func.id == "sorted":
                    violations.append(f"{py_file.name}: forbidden call to built-in sorted()")
                if isinstance(node.func, ast.Attribute) and node.func.attr == "sort":
                    violations.append(f"{py_file.name}: forbidden call to .sort()")

    assert not violations, "Academic integrity violations found:\n" + "\n".join(violations)


def test_services_layer_zero_streamlit_imports() -> None:
    """Verify strict separation of concerns: services/ has zero Streamlit imports."""
    violations: list[str] = []
    for py_file in sorted((PROJECT_ROOT / "services").glob("*.py")):
        tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    if alias.name.split(".")[0] == "streamlit":
                        violations.append(f"{py_file.name}: imports streamlit")
            elif isinstance(node, ast.ImportFrom):
                if (node.module or "").split(".")[0] == "streamlit":
                    violations.append(f"{py_file.name}: imports from streamlit")
    assert not violations, "\n".join(violations)


def test_bst_sole_root_delete_and_deep_inorder_successor() -> None:
    """Verify deleting a sole root node and deleting a 2-child node with a deep successor."""
    # Sole root deletion
    bst_single = ReportIDBST()
    bst_single.insert(_make_report(1050))
    res_sole = bst_single.delete(1050)
    assert res_sole.value.report_id == 1050
    assert bst_single.is_empty()
    assert bst_single.root is None

    # Deep inorder successor case (successor 1052 has a right child 1054!)
    bst = ReportIDBST()
    for rid in (1050, 1020, 1080, 1060, 1090, 1052, 1054):
        bst.insert(_make_report(rid))

    del_res = bst.delete(1050)
    assert del_res.value.report_id == 1050
    assert "1052" in del_res.telemetry.trace[0]["case"]
    assert bst.root.report.report_id == 1052
    assert [r.report_id for r in bst.inorder_traversal().value] == [
        1020,
        1052,
        1054,
        1060,
        1080,
        1090,
    ]


def test_circular_ticker_remove_active_interior_node() -> None:
    """Verify removing an interior node while `current_pointer` points directly to it."""
    ticker = PriorityAlertTicker()
    for rid in (4001, 4002, 4003):
        ticker.add_alert(_make_report(rid))

    # Advance active pointer to interior node 4002
    assert ticker.next_alert().value.report_id == 4002
    assert ticker.get_current_alert().report_id == 4002

    # Remove 4002 while active
    rem = ticker.remove_alert(4002)
    assert rem.value.report_id == 4002
    assert len(ticker) == 2
    assert ticker.get_current_alert().report_id == 4003
    assert ticker.verify_circular_invariant()
    # One more rotation wraps seamlessly back to 4001
    assert ticker.next_alert().value.report_id == 4001
