"""[CLO5 — Supporting Queue] From-scratch pointer-based FIFO Queue for BFS.

Implemented with linked `head` and `tail` pointers so `enqueue()` and
`dequeue()` both execute in strict O(1) time without `collections.deque` or
`list.pop(0)`.
"""

from __future__ import annotations

from typing import Any, Optional


class QueueNode:
    """Single node inside CustomQueue."""

    def __init__(self, value: Any, next_node: Optional[QueueNode] = None) -> None:
        self.value: Any = value
        self.next: Optional[QueueNode] = next_node


class CustomQueue:
    """Pure-Python linked FIFO queue powering Breadth-First Search (BFS)."""

    def __init__(self) -> None:
        self._head: Optional[QueueNode] = None
        self._tail: Optional[QueueNode] = None
        self._size: int = 0

    def __len__(self) -> int:
        return self._size

    def is_empty(self) -> bool:
        return self._size == 0

    def enqueue(self, value: Any) -> None:
        """Add an element to the back of the queue in O(1) time."""
        new_node = QueueNode(value)
        if self._tail is None:
            self._head = new_node
            self._tail = new_node
        else:
            self._tail.next = new_node
            self._tail = new_node
        self._size += 1

    def dequeue(self) -> Any:
        """Remove and return the front element in O(1) time."""
        if self._head is None:
            raise IndexError("Cannot dequeue from an empty CustomQueue.")
        value = self._head.value
        self._head = self._head.next
        if self._head is None:
            self._tail = None
        self._size -= 1
        return value

    def peek(self) -> Any:
        """Inspect the front element without removing it in O(1) time."""
        if self._head is None:
            raise IndexError("Cannot peek into an empty CustomQueue.")
        return self._head.value

    def to_list(self) -> list[Any]:
        """Return a snapshot of current queued items from front to back (for BFS trace)."""
        snapshot: list[Any] = []
        curr = self._head
        while curr is not None:
            snapshot.append(curr.value)
            curr = curr.next
        return snapshot
