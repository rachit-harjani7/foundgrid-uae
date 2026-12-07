"""Domain data models for FoundGrid (100% pure Python, zero UI imports)."""

from __future__ import annotations

from dataclasses import dataclass

HIGH_PRIORITY_CATEGORIES = (
    "Passport / ID",
    "Wallet / Purse",
    "Medical",
)

ALL_CATEGORIES = (
    "Passport / ID",
    "Wallet / Purse",
    "Medical",
    "Electronics",
    "Keys & Access Cards",
    "Bags & Apparel",
    "Academic / Books",
)


@dataclass
class FoundItemReport:
    """Represents a single found-item report logged at a city venue security desk."""

    report_id: int
    title: str
    category: str
    venue_id: str
    venue_name: str
    date_found: str  # ISO-like format "YYYY-MM-DD HH:MM" for direct string comparison
    priority_score: int  # 1 (lowest) to 100 (highest urgency/match priority)
    is_high_priority: bool
    status: str = "Unclaimed"
    finder_officer: str = "Desk Officer"
    storage_locker: str = "L-01"
    description: str = ""


@dataclass
class VerificationStage:
    """Represents one audit stage inside a claim's Doubly Linked List timeline."""

    stage_name: str
    timestamp: str
    officer_name: str
    notes: str = ""


@dataclass
class VenueInfo:
    """Represents a city commute venue node in the undirected CityVenueGraph."""

    venue_id: str
    name: str
    zone: str
    x: float  # Schematic horizontal coordinate (0..1000) for SVG map rendering
    y: float  # Schematic vertical coordinate (0..560) for SVG map rendering
