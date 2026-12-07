"""Deterministic realistic UAE / Dubai seed data for FoundGrid startup and Demo Reset.

Models a real-life Dubai & UAE cross-venue commute network connecting:
  - Dubai International Academic City (DIAC) & Dubai Knowledge Park
  - RTA Dubai Metro Red/Green Lines & RTA Taxi Hubs
  - The Dubai Mall & Mall of the Emirates
  - DIFC Gate Village, Dubai Marina / JBR Tram, and DXB Airport Terminal 3

Constructs:
  - 11 connected UAE venues forming a 5-ring BFS commute network
  - 28 realistic found-item reports inserted in median-balanced Report ID order
    (root #1050, tree height 5) so ReportIDBST immediately showcases balanced
    lookups plus live Leaf, 1-Child, and 2-Children deletion candidates
  - 7 high-priority urgent items pre-registered in PriorityAlertTicker
  - 4 sample multi-stage ClaimVerificationTimeline histories (including a
    disputed claim ready for Step Backward / Step Forward auditing)
"""

from __future__ import annotations

from core_dsa.doubly_linked_list import ClaimVerificationTimeline
from core_dsa.models import (
    HIGH_PRIORITY_CATEGORIES,
    FoundItemReport,
    VenueInfo,
    VerificationStage,
)
from core_dsa.venue_graph import CityVenueGraph


def build_seed_venue_graph() -> CityVenueGraph:
    """Create the 11-venue UAE / Dubai commute graph with 16 undirected corridors."""
    graph = CityVenueGraph()
    venues = [
        VenueInfo("V02", "DIAC Knowledge Library", "Academic City", 115, 125),
        VenueInfo("V01", "Dubai Knowledge Park", "Academic Hub", 250, 225),
        VenueInfo("V03", "Academic City Hub", "Academic City", 115, 355),
        VenueInfo("V04", "DMCC Metro Station", "RTA Red Line", 405, 145),
        VenueInfo("V06", "RTA Taxi Hub Al Barsha", "RTA Road Hub", 385, 375),
        VenueInfo("V05", "BurJuman Interchange", "RTA Metro Hub", 545, 260),
        VenueInfo("V07", "The Dubai Mall Link", "Downtown Retail", 705, 135),
        VenueInfo("V08", "Mall of the Emirates", "Al Barsha Retail", 878, 135),
        VenueInfo("V09", "DIFC Gate Village", "Financial Hub", 715, 365),
        VenueInfo("V10", "Dubai Marina / JBR Tram", "Waterfront Tram", 550, 465),
        VenueInfo("V11", "DXB Airport Terminal 3", "Emirates Hub", 885, 365),
    ]
    for venue in venues:
        graph.add_venue(venue)

    corridors = [
        ("V02", "V01"),
        ("V02", "V03"),
        ("V01", "V03"),
        ("V01", "V04"),
        ("V03", "V06"),
        ("V04", "V05"),
        ("V06", "V05"),
        ("V04", "V07"),
        ("V05", "V07"),
        ("V07", "V08"),
        ("V05", "V09"),
        ("V06", "V10"),
        ("V05", "V10"),
        ("V09", "V10"),
        ("V09", "V11"),
        ("V08", "V11"),
    ]
    for a, b in corridors:
        graph.add_corridor(a, b)

    return graph


def build_seed_reports(graph: CityVenueGraph) -> list[FoundItemReport]:
    """Return 28 realistic UAE found items ordered for a balanced 5-level initial BST."""
    # Order follows median-first levels:
    # L0: 1050
    # L1: 1025, 1075
    # L2: 1012, 1038, 1062, 1088
    # L3: 1006, 1018, 1031, 1044, 1056 (1-child), 1068 (1-child), 1081, 1094 (1-child)
    # L4: 1003, 1009, 1015, 1021, 1028, 1034, 1041, 1047, 1053, 1065, 1078, 1085, 1097
    raw_specs = [
        (1050, "UAE Biometric Passport (Navy Cover)", "Passport / ID", "V05", "2026-12-06 08:15", 99, "Ofc. Fatima Al Mansoori", "A-01", "Found near BurJuman Red-to-Green Line transfer gate; Emirates boarding stub inside."),
        (1025, "Nol Gold Card & Navy Leather Wallet", "Wallet / Purse", "V04", "2026-12-06 08:40", 90, "Ofc. Rashid Al Falasi", "A-04", "Contains RTA Nol Gold card and ADCB debit card; logged at DMCC Station Master desk."),
        (1075, "EpiPen Auto-Injector Medical Pouch", "Medical", "V07", "2026-12-06 09:05", 98, "Ofc. Priya Nair", "M-01", "Red zippered emergency pouch found on The Dubai Mall Metro Link travelator."),
        (1012, "Space Gray MacBook Air 13-inch", "Electronics", "V02", "2026-12-06 09:20", 74, "Ofc. Omar Al Suwaidi", "E-02", "Left at DIAC Knowledge Library Quiet Study Pod 14 with geometric Dubai skyline sticker."),
        (1038, "University Student ID & DIAC Lab Badge", "Passport / ID", "V01", "2026-12-06 09:35", 93, "Ofc. Mariam Al Hashimi", "A-06", "Dropped beside Dubai Knowledge Park Block 2B turnstile on teal lanyard."),
        (1062, "Sony WH-1000XM5 Headphones", "Electronics", "V08", "2026-12-06 09:50", 68, "Ofc. Tariq Al Blooshi", "E-05", "Matte black headphones inside hard case near Ski Dubai viewing atrium at MOE."),
        (1088, "UAE Emirates ID Smart Card", "Passport / ID", "V11", "2026-12-06 10:05", 96, "Ofc. Zayed Al Nuaimi", "A-02", "Turned in at DXB Terminal 3 Smart Gate Concourse B security counter."),
        (1006, "Nissan Patrol Smart Key + Villa Keys", "Keys & Access Cards", "V06", "2026-12-06 10:15", 58, "Ofc. Hassan Al Dhaheri", "K-03", "Leather key fob with brass villa key recovered from RTA Hala Taxi dispatch bay."),
        (1018, "iPad Air with Apple Pencil", "Electronics", "V03", "2026-12-06 10:25", 72, "Ofc. Mariam Al Hashimi", "E-07", "Found charging near Academic City Student Hub specialty coffee bar."),
        (1031, "Olive Canvas Laptop Backpack", "Bags & Apparel", "V04", "2026-12-06 10:40", 42, "Ofc. Rashid Al Falasi", "B-11", "Left on DMCC Platform 1 bench; holds notebook, UK 3-pin charger, and flask."),
        (1044, "Insulin Cooling Case & Glucometer", "Medical", "V05", "2026-12-06 10:55", 97, "Ofc. Fatima Al Mansoori", "M-02", "Compact insulated diabetes travel kit left inside Gold Class waiting lounge."),
        (1056, "Data Structures & Algorithms Textbook", "Academic / Books", "V02", "2026-12-06 11:10", 34, "Ofc. Omar Al Suwaidi", "C-08", "4th Edition hardcover with sticky tabs on Trees, BST Deletion & BFS Graphs."),
        (1068, "AirPods Pro (2nd Gen) Charging Case", "Electronics", "V09", "2026-12-06 11:25", 66, "Ofc. Hamdan Al Kaabi", "E-09", "White MagSafe case in sand-colored silicone sleeve found at DIFC Gate Village."),
        (1081, "Burgundy Cardholder & Nol Silver Card", "Wallet / Purse", "V10", "2026-12-06 11:40", 88, "Ofc. Layla Al Shamsi", "A-09", "Contains RTA Nol Silver card and Marina Walk gym pass; found on JBR Tram platform."),
        (1094, "AI & Robotics Lab RFID Clearance Card", "Keys & Access Cards", "V01", "2026-12-06 11:55", 55, "Ofc. Mariam Al Hashimi", "K-07", "Found near Knowledge Park RTA Feeder Bus F36 stop."),
        (1003, "Hydro Flask Insulated Bottle (750ml)", "Bags & Apparel", "V03", "2026-12-06 12:05", 22, "Ofc. Omar Al Suwaidi", "B-02", "Matte desert-sand bottle left beside Student Hub printing kiosk."),
        (1009, "Casio Scientific Calculator FX-991EX", "Academic / Books", "V02", "2026-12-06 12:20", 38, "Ofc. Omar Al Suwaidi", "C-04", "Initials 'A.M.' etched on back cover; found in Exam Hall B."),
        (1015, "Ray-Ban Prescription Glasses in Case", "Bags & Apparel", "V07", "2026-12-06 12:35", 46, "Ofc. Priya Nair", "B-06", "Tortoiseshell frames inside black leather case near Dubai Mall Fountain exit."),
        (1021, "Samsung Galaxy S24 Ultra (Titanium)", "Electronics", "V06", "2026-12-06 12:50", 73, "Ofc. Hassan Al Dhaheri", "E-01", "Recovered from backseat of RTA Taxi #4182; lock screen shows Burj Khalifa wallpaper."),
        (1028, "Engineering Grid Notebook & USB-C SSD", "Academic / Books", "V03", "2026-12-06 13:05", 36, "Ofc. Mariam Al Hashimi", "C-12", "Black spiral notebook with 128GB metallic USB-C drive clipped inside."),
        (1034, "DIAC Residence Hall Master Keychain", "Keys & Access Cards", "V01", "2026-12-06 13:20", 52, "Ofc. Mariam Al Hashimi", "K-05", "Two keys with red Academic City student residence tag."),
        (1041, "SanDisk Extreme 1TB Portable SSD", "Electronics", "V05", "2026-12-06 13:35", 71, "Ofc. Fatima Al Mansoori", "E-11", "Rugged black/orange SSD found next to Nol top-up kiosk at BurJuman."),
        (1047, "UV Sun Umbrella (Charcoal Compact)", "Bags & Apparel", "V04", "2026-12-06 13:50", 18, "Ofc. Rashid Al Falasi", "B-14", "Left near DMCC Metro JLT footbridge escalator."),
        (1053, "Logitech Spotlight Laser Presenter", "Electronics", "V09", "2026-12-06 14:05", 61, "Ofc. Hamdan Al Kaabi", "E-14", "Slate-gray presenter left after fintech briefing at DIFC Gate Avenue."),
        (1065, "Light Linen Overshirt (Sand Beige)", "Bags & Apparel", "V10", "2026-12-06 14:20", 29, "Ofc. Layla Al Shamsi", "B-19", "Folded over bench at Dubai Marina / JBR Tram Stop 1."),
        (1078, "Kindle Paperwhite Signature Edition", "Electronics", "V08", "2026-12-06 14:35", 64, "Ofc. Tariq Al Blooshi", "E-16", "Blue magnetic cover; found at Mall of the Emirates East Food Court."),
        (1085, "Tan Leather 15-inch Laptop Sleeve", "Bags & Apparel", "V11", "2026-12-06 14:50", 40, "Ofc. Zayed Al Nuaimi", "B-21", "Empty tan sleeve left at DXB Terminal 3 Arrivals Costa seating area."),
        (1097, "DIFC Corporate Tower Proximity Card", "Keys & Access Cards", "V09", "2026-12-06 15:05", 57, "Ofc. Hamdan Al Kaabi", "K-10", "White RFID building access badge in clear holder near Gate Village 4."),
    ]

    reports: list[FoundItemReport] = []
    for rid, title, cat, vid, dt, prio, officer, locker, desc in raw_specs:
        venue = graph.get_venue(vid)
        venue_name = venue.name if venue is not None else vid
        reports.append(
            FoundItemReport(
                report_id=rid,
                title=title,
                category=cat,
                venue_id=vid,
                venue_name=venue_name,
                date_found=dt,
                priority_score=prio,
                is_high_priority=(cat in HIGH_PRIORITY_CATEGORIES),
                status="Unclaimed",
                finder_officer=officer,
                storage_locker=locker,
                description=desc,
            )
        )
    return reports


def build_seed_claim_timelines() -> dict[str, ClaimVerificationTimeline]:
    """Create 4 realistic UAE Doubly Linked List claim timelines at varying audit stages."""
    timelines: dict[str, ClaimVerificationTimeline] = {}

    # Claim 1: Active high-priority UAE passport verification
    c1 = ClaimVerificationTimeline("CLM-201", 1050, "UAE Biometric Passport (Navy Cover)")
    for stage in (
        VerificationStage("Reported Lost", "2026-12-06 08:30", "RTA Lost & Found Portal", "Commuter reported missing passport after DMCC → BurJuman Metro transfer."),
        VerificationStage("Potential Match Flagged", "2026-12-06 08:42", "Ofc. Fatima Al Mansoori", "BFS commute search matched Report #1050 at BurJuman Interchange (1 hop)."),
        VerificationStage("Security Desk Holding", "2026-12-06 09:00", "Ofc. Fatima Al Mansoori", "Sealed in high-security RTA Vault Locker A-01 pending UAE PASS verification."),
        VerificationStage("Owner ID Verified", "2026-12-06 10:15", "Supv. Khalid Al Mazrouei", "UAE PASS digital identity and Emirates PNR booking reference confirmed."),
    ):
        c1.append_stage(stage)
    timelines[c1.claim_id] = c1

    # Claim 2: Disputed laptop claim positioned mid-timeline for instant prev/next demo
    c2 = ClaimVerificationTimeline("CLM-202", 1012, "Space Gray MacBook Air 13-inch")
    for stage in (
        VerificationStage("Reported Lost", "2026-12-06 09:45", "DIAC Helpdesk", "Student reported MacBook Air missing from Quiet Study Pod 14."),
        VerificationStage("Potential Match Flagged", "2026-12-06 10:02", "Ofc. Omar Al Suwaidi", "Matched against Report #1012 logged at DIAC Knowledge Library."),
        VerificationStage("Security Desk Holding", "2026-12-06 10:18", "Ofc. Omar Al Suwaidi", "Held in Locker E-02; Apple serial number verification pending."),
        VerificationStage("Owner ID Verified", "2026-12-06 11:05", "Ofc. Omar Al Suwaidi", "Initial university badge matched; second claimant raised ownership dispute."),
        VerificationStage("Supervisor Audit Hold", "2026-12-06 11:20", "Supv. Khalid Al Mazrouei", "Flagged for audit — step backward (prev) to re-verify AppleCare receipt."),
    ):
        c2.append_stage(stage)
    c2.step_backward()
    c2.step_backward()
    timelines[c2.claim_id] = c2

    # Claim 3: Urgent medical EpiPen claim at The Dubai Mall
    c3 = ClaimVerificationTimeline("CLM-203", 1075, "EpiPen Auto-Injector Medical Pouch")
    for stage in (
        VerificationStage("Reported Lost", "2026-12-06 09:18", "Dubai Mall Concierge", "Urgent tourist call regarding lost allergy medication pouch on Metro Link."),
        VerificationStage("Potential Match Flagged", "2026-12-06 09:22", "Ofc. Priya Nair", "Broadcast via Circular Priority Alert Ticker; matched Locker M-01."),
        VerificationStage("Security Desk Holding", "2026-12-06 09:25", "Ofc. Priya Nair", "Ready for immediate express handoff at Dubai Mall Guest Services Desk."),
    ):
        c3.append_stage(stage)
    timelines[c3.claim_id] = c3

    # Claim 4: Completed Nol Gold wallet claim at DMCC Metro
    c4 = ClaimVerificationTimeline("CLM-204", 1025, "Nol Gold Card & Navy Leather Wallet")
    for stage in (
        VerificationStage("Reported Lost", "2026-12-06 08:55", "RTA Metro Desk", "Commuter reported lost navy wallet near DMCC JLT exit."),
        VerificationStage("Potential Match Flagged", "2026-12-06 09:10", "Ofc. Rashid Al Falasi", "Matched Report #1025 by Nol Gold card tag number."),
        VerificationStage("Security Desk Holding", "2026-12-06 09:15", "Ofc. Rashid Al Falasi", "Transferred to Station Master Vault A-04."),
        VerificationStage("Owner ID Verified", "2026-12-06 10:40", "Ofc. Rashid Al Falasi", "Emirates ID matched bank card name inside wallet."),
        VerificationStage("Claimed & Closed", "2026-12-06 10:45", "Ofc. Rashid Al Falasi", "Signed RTA digital release form; ready to close inventory record."),
    ):
        c4.append_stage(stage)
    timelines[c4.claim_id] = c4

    return timelines
