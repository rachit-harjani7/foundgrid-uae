"""Pure-Python Core DSA package for FoundGrid (ZERO Streamlit imports)."""

from core_dsa.benchmark import generate_synthetic_reports, run_scaling_benchmarks
from core_dsa.bst import BSTNode, ReportIDBST
from core_dsa.circular_linked_list import CircularNode, PriorityAlertTicker
from core_dsa.custom_queue import CustomQueue, QueueNode
from core_dsa.doubly_linked_list import ClaimVerificationTimeline, DoublyNode
from core_dsa.fixed_array import CapacityOverflowError, FixedCapacityArray
from core_dsa.models import (
    ALL_CATEGORIES,
    HIGH_PRIORITY_CATEGORIES,
    FoundItemReport,
    VenueInfo,
    VerificationStage,
)
from core_dsa.searching import binary_search_by_id, linear_search_by_id
from core_dsa.singly_linked_list import SinglyNode, UnclaimedInventoryList
from core_dsa.sorting import (
    bubble_sort_reports,
    insertion_sort_generic,
    insertion_sort_reports,
    prepare_dataset_order,
)
from core_dsa.telemetry import OperationResult, OperationTelemetry, Stopwatch
from core_dsa.venue_graph import CityVenueGraph

__all__ = [
    "ALL_CATEGORIES",
    "HIGH_PRIORITY_CATEGORIES",
    "FoundItemReport",
    "VerificationStage",
    "VenueInfo",
    "OperationTelemetry",
    "OperationResult",
    "Stopwatch",
    "CapacityOverflowError",
    "FixedCapacityArray",
    "SinglyNode",
    "UnclaimedInventoryList",
    "DoublyNode",
    "ClaimVerificationTimeline",
    "CircularNode",
    "PriorityAlertTicker",
    "linear_search_by_id",
    "binary_search_by_id",
    "bubble_sort_reports",
    "insertion_sort_reports",
    "insertion_sort_generic",
    "prepare_dataset_order",
    "BSTNode",
    "ReportIDBST",
    "QueueNode",
    "CustomQueue",
    "CityVenueGraph",
    "generate_synthetic_reports",
    "run_scaling_benchmarks",
]
