"""Generate the sample script JSON for Script 2 (grammar video: 很 / hen)."""

import json
import os

OUT = os.path.join(os.path.dirname(__file__), "..", "assets", "script_02_hen.json")

data = {
    "title": "The Grammar Mistake That Outs You Instantly",
    "channel": "YellowPanda",
    "voice": "en-US-GuyNeural",
    "lines": [
        {"text": "You say Wo hen hao and think you sound fluent.",
         "caption": "You say 我很好 and think you sound fluent."},
        {"text": "A native speaker clocks you in one second.",
         "caption": "A native speaker clocks you in one second."},
        {"text": "Here's why.",
         "caption": "Here's why."},
        {"text": "Hen is not very. It's just... grammar glue.",
         "caption": "很 (hěn) isn't 'very.' It's just... grammar glue.",
         "hanzi": "很", "pinyin": "hěn"},
        {"text": "Chinese adjectives need something before them, or the sentence feels broken.",
         "caption": "Adjectives need *something* before them, or it feels broken."},
        {"text": "So Wo hao sounds like you're announcing a fight. Wo hen hao just sounds normal.",
         "caption": "我好 sounds like a challenge. 我很好 sounds normal.",
         "hanzi": "我好 → 我很好"},
        {"text": "But say Wo feichang hao, extremely good, and now you sound like a brochure.",
         "caption": "我非常好 ('EXTREMELY good') now you sound like a brochure.",
         "hanzi": "非常", "pinyin": "fēicháng"},
        {"text": "The fix: default to hen. Save feichang for when you mean it.",
         "caption": "The fix: default to 很. Save 非常 for when you mean it."},
        {"text": "One word. Completely changes how you sound.",
         "caption": "One word. Completely changes how you sound."}
    ]
}

os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

print(f"Wrote {OUT}")
