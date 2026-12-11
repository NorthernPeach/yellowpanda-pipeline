"""
YellowPanda script schema.

Every video is authored as a JSON file with this shape. This is the single
source of truth that drives narration (TTS), captions, and the scene list.
"""

from dataclasses import dataclass, field
from typing import Optional
import json


@dataclass
class Line:
    text: str                  # what's spoken / narrated (English or mixed)
    caption: str                # what's shown on screen (can differ slightly from spoken text)
    hanzi: Optional[str] = None     # Chinese characters to render big on screen, if any
    pinyin: Optional[str] = None    # pinyin under the hanzi, if any
    duration_hint: Optional[float] = None  # seconds; if None, computed from audio length


@dataclass
class VideoScript:
    title: str
    channel: str
    lines: list[Line] = field(default_factory=list)
    voice: str = "en-US-GuyNeural"   # edge-tts voice id; swap per language/tone

    @staticmethod
    def from_json(path: str) -> "VideoScript":
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        lines = [Line(**l) for l in data["lines"]]
        return VideoScript(
            title=data["title"],
            channel=data.get("channel", "YellowPanda"),
            lines=lines,
            voice=data.get("voice", "en-US-GuyNeural"),
        )

    def to_json(self, path: str):
        data = {
            "title": self.title,
            "channel": self.channel,
            "voice": self.voice,
            "lines": [l.__dict__ for l in self.lines],
        }
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
