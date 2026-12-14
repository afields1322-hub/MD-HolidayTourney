from typing import Protocol
from ..schemas import NormalizedGamePayload


class GameIngestAdapter(Protocol):
    """
    Pluggable game ingestion interface.
    Phase 1: PhotoOCRAdapter (Gemini Vision on hospitality room stat sheets).
    Phase 2: HudlAdapter (CSV/JSON export or API pull from Hudl).
    """
    source_name: str

    def extract(self, raw_bytes: bytes, mime_type: str, team_names: list[str]) -> NormalizedGamePayload:
        ...
