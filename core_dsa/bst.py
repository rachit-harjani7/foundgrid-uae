"""[CLO5 — Binary Search Tree] Live dynamic index keyed by unique integer Report ID.

Supports:
  - `insert(report)`: O(h) average O(log n) dynamic insertion with 0 array shifts
  - `search(report_id)`: O(h) lookup returning exact root-to-target traversal path
  - `delete(report_id)`: Explicitly handles all 3 textbook BST deletion cases:
      Case 1: Leaf node (0 children)
      Case 2: Node with 1 child (left OR right)
      Case 3: Node with 2 children (replaced by inorder successor = min of right subtree)
  - `inorder_traversal()`: O(n) Left -> Node -> Right sorted ascending report IDs
"""

from __future__ import annotations

from typing import Optional

from core_dsa.models import FoundItemReport
from core_dsa.telemetry import OperationResult, OperationTelemetry, Stopwatch


class BSTNode:
    """Binary Search Tree node keyed by `report.report_id`."""

    def __init__(self, report: FoundItemReport) -> None:
        self.report: FoundItemReport = report
        self.left: Optional[BSTNode] = None
        self.right: Optional[BSTNode] = None


class ReportIDBST:
    """Dynamic Binary Search Tree indexing FoundItemReports by integer `report_id`."""

    def __init__(self) -> None:
        self.root: Optional[BSTNode] = None
        self.size: int = 0

    def __len__(self) -> int:
        return self.size

    def is_empty(self) -> bool:
        return self.root is None

    def insert(self, report: FoundItemReport) -> OperationResult:
        """Insert `report` by `report_id` in O(h) time without any array shifting."""
        comparisons = 0
        pointer_ops = 0
        path: list[int] = []
        inserted = False

        with Stopwatch() as timer:
            new_node = BSTNode(report)
            if self.root is None:
                self.root = new_node
                self.size = 1
                pointer_ops = 1
                path.append(report.report_id)
                inserted = True
            else:
                curr: Optional[BSTNode] = self.root
                while curr is not None:
                    path.append(curr.report.report_id)
                    comparisons += 1
                    if report.report_id == curr.report.report_id:
                        # Duplicate ID rejected to keep keys unique.
                        inserted = False
                        break
                    elif report.report_id < curr.report.report_id:
                        if curr.left is None:
                            curr.left = new_node
                            self.size += 1
                            pointer_ops = 1
                            path.append(report.report_id)
                            inserted = True
                            break
                        curr = curr.left
                    else:
                        if curr.right is None:
                            curr.right = new_node
                            self.size += 1
                            pointer_ops = 1
                            path.append(report.report_id)
                            inserted = True
                            break
                        curr = curr.right

        telemetry = OperationTelemetry(
            operation_name=f"BST Insert (#{report.report_id})",
            clo_tag="CLO5",
            dsa_module="core_dsa/bst.py",
            data_structure="Binary Search Tree (ReportIDBST)",
            time_complexity="O(log n) avg | O(n) worst",
            space_complexity="O(1) iterative",
            comparisons=comparisons,
            mutations=pointer_ops,
            mutation_label="pointer links",
            elapsed_ms=timer.elapsed_ms,
            elapsed_us=timer.elapsed_us,
            trace=[{"path": path, "inserted": inserted}],
            notes=(
                f"Inserted #{report.report_id} via path {' -> '.join(str(x) for x in path)}"
                if inserted
                else f"Duplicate Report ID #{report.report_id} rejected."
            ),
        )
        return OperationResult(value=inserted, telemetry=telemetry)

    def search(self, report_id: int) -> OperationResult:
        """Search for `report_id` and return exact root-to-target traversal path."""
        comparisons = 0
        path: list[int] = []
        steps: list[str] = []
        found: Optional[FoundItemReport] = None

        with Stopwatch() as timer:
            curr = self.root
            while curr is not None:
                curr_id = curr.report.report_id
                path.append(curr_id)
                comparisons += 1
                if report_id == curr_id:
                    found = curr.report
                    steps.append(f"Node #{curr_id}: MATCH")
                    break
                elif report_id < curr_id:
                    steps.append(f"Node #{curr_id}: {report_id} < {curr_id} -> go LEFT")
                    curr = curr.left
                else:
                    steps.append(f"Node #{curr_id}: {report_id} > {curr_id} -> go RIGHT")
                    curr = curr.right

        telemetry = OperationTelemetry(
            operation_name=f"BST Search (#{report_id})",
            clo_tag="CLO5",
            dsa_module="core_dsa/bst.py",
            data_structure="Binary Search Tree (ReportIDBST)",
            time_complexity="O(log n) avg | O(n) worst",
            space_complexity="O(1) iterative",
            comparisons=comparisons,
            mutations=0,
            mutation_label="pointer links",
            elapsed_ms=timer.elapsed_ms,
            elapsed_us=timer.elapsed_us,
            trace=[{"path": path, "steps": steps}],
            notes=(
                f"Found #{report_id} along path: {' -> '.join(str(x) for x in path)}"
                if found is not None
                else f"Report #{report_id} not found (visited: {' -> '.join(str(x) for x in path) or 'empty tree'})"
            ),
        )
        return OperationResult(value=found, telemetry=telemetry)

    def _find_min_node(self, node: BSTNode) -> BSTNode:
        """Return the leftmost (minimum-key) node in `node`'s subtree (inorder successor)."""
        curr = node
        while curr.left is not None:
            curr = curr.left
        return curr

    def delete(self, report_id: int) -> OperationResult:
        """Delete `report_id` explicitly handling Leaf, 1-Child, and 2-Children cases."""
        comparisons = 0
        pointer_ops = 0
        deleted_report: Optional[FoundItemReport] = None
        case_triggered = "Not Found"
        visited_path: list[int] = []

        def _delete_recursive(node: Optional[BSTNode], target_id: int) -> Optional[BSTNode]:
            nonlocal comparisons, pointer_ops, deleted_report, case_triggered
            if node is None:
                return None

            visited_path.append(node.report.report_id)
            comparisons += 1

            if target_id < node.report.report_id:
                node.left = _delete_recursive(node.left, target_id)
                return node
            if target_id > node.report.report_id:
                node.right = _delete_recursive(node.right, target_id)
                return node

            # Target node located — record the report being removed (first time only).
            if deleted_report is None:
                deleted_report = node.report

            # Case 1: Leaf node (0 children).
            if node.left is None and node.right is None:
                if case_triggered == "Not Found":
                    case_triggered = "Case 1: Leaf Node (0 children)"
                pointer_ops += 1
                return None

            # Case 2: Exactly 1 child (right only or left only).
            if node.left is None:
                if case_triggered == "Not Found":
                    case_triggered = "Case 2: Single Right Child"
                pointer_ops += 1
                return node.right
            if node.right is None:
                if case_triggered == "Not Found":
                    case_triggered = "Case 2: Single Left Child"
                pointer_ops += 1
                return node.left

            # Case 3: Two children — find inorder successor (smallest node in right subtree).
            successor = self._find_min_node(node.right)
            case_triggered = (
                f"Case 3: Two Children (replaced with Inorder Successor #{successor.report.report_id})"
            )
            node.report = successor.report
            pointer_ops += 1
            # Remove the duplicate inorder successor from the right subtree.
            node.right = _delete_recursive(node.right, successor.report.report_id)
            return node

        with Stopwatch() as timer:
            self.root = _delete_recursive(self.root, report_id)
            if deleted_report is not None:
                self.size -= 1

        telemetry = OperationTelemetry(
            operation_name=f"BST Delete (#{report_id})",
            clo_tag="CLO5",
            dsa_module="core_dsa/bst.py",
            data_structure="Binary Search Tree (ReportIDBST)",
            time_complexity="O(log n) avg | O(n) worst",
            space_complexity="O(h) recursion stack",
            comparisons=comparisons,
            mutations=pointer_ops,
            mutation_label="pointer relinks",
            elapsed_ms=timer.elapsed_ms,
            elapsed_us=timer.elapsed_us,
            trace=[
                {
                    "case": case_triggered,
                    "path": visited_path,
                    "deleted": deleted_report is not None,
                }
            ],
            notes=(
                f"Deleted #{report_id} — {case_triggered}."
                if deleted_report is not None
                else f"Report #{report_id} not found in BST."
            ),
        )
        return OperationResult(value=deleted_report, telemetry=telemetry)

    def inorder_traversal(self) -> OperationResult:
        """Return all reports in strictly ascending `report_id` order (Left -> Node -> Right)."""
        ordered: list[FoundItemReport] = []
        visited_ids: list[int] = []

        def _inorder(node: Optional[BSTNode]) -> None:
            if node is None:
                return
            _inorder(node.left)
            ordered.append(node.report)
            visited_ids.append(node.report.report_id)
            _inorder(node.right)

        with Stopwatch() as timer:
            _inorder(self.root)

        telemetry = OperationTelemetry(
            operation_name="BST Inorder Traversal",
            clo_tag="CLO5",
            dsa_module="core_dsa/bst.py",
            data_structure="Binary Search Tree (ReportIDBST)",
            time_complexity="O(n)",
            space_complexity="O(h) recursion stack",
            comparisons=len(ordered),
            mutations=0,
            mutation_label="pointer links",
            elapsed_ms=timer.elapsed_ms,
            elapsed_us=timer.elapsed_us,
            trace=[{"sorted_ids": visited_ids}],
            notes=f"Produced {len(ordered)} report(s) in ascending Report ID order.",
        )
        return OperationResult(value=ordered, telemetry=telemetry)

    def tree_height(self) -> int:
        """Compute current tree height (0 for empty tree, 1 for single root node)."""
        def _height(node: Optional[BSTNode]) -> int:
            if node is None:
                return 0
            left_h = _height(node.left)
            right_h = _height(node.right)
            return 1 + (left_h if left_h >= right_h else right_h)

        return _height(self.root)

    def find_deletion_case_examples(self) -> dict[str, Optional[int]]:
        """Identify one live Report ID for each BST deletion case (Leaf, 1-Child, 2-Children)."""
        examples: dict[str, Optional[int]] = {
            "leaf": None,
            "one_child": None,
            "two_children": None,
        }

        def _scan(node: Optional[BSTNode]) -> None:
            if node is None:
                return
            has_left = node.left is not None
            has_right = node.right is not None
            if not has_left and not has_right and examples["leaf"] is None:
                examples["leaf"] = node.report.report_id
            elif (has_left != has_right) and examples["one_child"] is None:
                examples["one_child"] = node.report.report_id
            elif has_left and has_right and examples["two_children"] is None:
                # Prefer a non-root 2-child node if available, else root.
                if node is not self.root:
                    examples["two_children"] = node.report.report_id
            _scan(node.left)
            _scan(node.right)

        _scan(self.root)
        if (
            examples["two_children"] is None
            and self.root is not None
            and self.root.left is not None
            and self.root.right is not None
        ):
            examples["two_children"] = self.root.report.report_id
        return examples

    def export_tree_layout(self) -> dict[str, object]:
        """Assign inorder-spaced (x, depth) coordinates and parent-child edges for SVG rendering."""
        nodes: list[dict[str, object]] = []
        edges: list[dict[str, object]] = []
        x_counter = 0

        def _layout(node: Optional[BSTNode], depth: int) -> Optional[dict[str, object]]:
            nonlocal x_counter
            if node is None:
                return None

            left_meta = _layout(node.left, depth + 1)
            my_x = x_counter
            x_counter += 1
            meta: dict[str, object] = {
                "report_id": node.report.report_id,
                "title": node.report.title,
                "category": node.report.category,
                "x_index": my_x,
                "depth": depth,
                "is_root": node is self.root,
                "child_count": int(node.left is not None) + int(node.right is not None),
            }
            nodes.append(meta)
            right_meta = _layout(node.right, depth + 1)

            if left_meta is not None:
                edges.append(
                    {
                        "parent_id": node.report.report_id,
                        "child_id": left_meta["report_id"],
                        "side": "L",
                    }
                )
            if right_meta is not None:
                edges.append(
                    {
                        "parent_id": node.report.report_id,
                        "child_id": right_meta["report_id"],
                        "side": "R",
                    }
                )
            return meta

        _layout(self.root, 0)
        return {
            "nodes": nodes,
            "edges": edges,
            "count": self.size,
            "height": self.tree_height(),
        }
