from google import genai
from google.genai import types

from ..config import settings
from ..schemas import NormalizedGamePayload


class PhotoOCRAdapter:
    source_name = "photo_ocr"

    def __init__(self) -> None:
        if not settings.gemini_api_key:
            raise RuntimeError("GEMINI_API_KEY is not configured.")
        self.client = genai.Client(api_key=settings.gemini_api_key)

    def extract(self, raw_bytes: bytes, mime_type: str, team_names: list[str]) -> NormalizedGamePayload:
        known_teams = ", ".join(team_names) if team_names else "Unknown"
        prompt = f"""
You are extracting a high school boys basketball box score from a printed Mater Dei Christmas Tournament stat sheet.

Known tournament teams: {known_teams}
Match team names to the closest known team name above.

Extraction rules:
1. Extract BOTH teams (home and away), including team totals AND every player row that recorded stats or played.
2. Distinguish 2-point field goals (fg2m, fg2a) from 3-point field goals (fg3m, fg3a).
   - If the sheet prints total FG (FGM-FGA) and 3PT (3PM-3PA), compute fg2m = FGM - 3PM and fg2a = FGA - 3PA.
3. Verify for every player that pts == (fg2m * 2) + (fg3m * 3) + ftm.
4. Separate offensive rebounds (orb) and defensive rebounds (drb) if shown; if only total rebounds are shown, put them in drb and 0 in orb.
5. Split player names into first_name and last_name where possible (if only last name is printed, leave first_name empty).
6. Return strictly valid JSON matching the requested schema.
"""
        response = self.client.models.generate_content(
            model=settings.gemini_model,
            contents=[
                types.Part.from_bytes(data=raw_bytes, mime_type=mime_type),
                prompt,
            ],
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=NormalizedGamePayload,
                temperature=0.0,
            ),
        )
        return NormalizedGamePayload.model_validate_json(response.text)
