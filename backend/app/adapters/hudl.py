from ..schemas import NormalizedGamePayload


class HudlAdapter:
    """
    Phase 2 placeholder for direct Hudl stat export / API ingestion.
    Implement extract() to map Hudl box-score JSON/CSV into NormalizedGamePayload
    so the exact same review UI, validation checks, and TER engine run unchanged.
    """
    source_name = "hudl"

    def extract(self, raw_bytes: bytes, mime_type: str, team_names: list[str]) -> NormalizedGamePayload:
        raise NotImplementedError("Hudl integration is planned for Phase 2.")
