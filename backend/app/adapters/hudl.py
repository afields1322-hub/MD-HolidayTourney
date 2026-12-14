from ..schemas import NormalizedGamePayload


class HudlAdapter:
    source_name = "hudl"

    def extract(self, raw_bytes: bytes, mime_type: str, team_names: list[str]) -> NormalizedGamePayload:
        raise NotImplementedError("Hudl integration is planned for Phase 2.")
