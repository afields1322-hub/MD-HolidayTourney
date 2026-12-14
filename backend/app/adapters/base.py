from typing import Protocol
from ..schemas import NormalizedGamePayload


class GameIngestAdapter(Protocol):
    source_name: str

    def extract(self, raw_bytes: bytes, mime_type: str, team_names: list[str]) -> NormalizedGamePayload:
        ...
