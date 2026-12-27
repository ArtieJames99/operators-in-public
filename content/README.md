# Adding a day

One JSON file per delivered day in `content/days/`, for example `content/days/day-001-lifeline-product-finder.json`.
Put the day's skill file at `content/skills/<skillSlug>/SKILL.md`. Then run `python3 tools/build.py`.

Only `"status": "published"` is built. `draft` and `gate-pending` stay off the site. Because this repo is public,
keep draft and gate-pending day files out of it until they pass the posting gate.

```json
{
  "day": 1,
  "date": "YYYY-MM-DD",
  "status": "published",
  "business": "Business name",
  "storyTitle": "What happened, in story words",
  "lesson": "The lesson in one plain sentence.",
  "skillName": "Plain skill name",
  "skillSlug": "plain-skill-name",
  "skillType": "Optional type for the library filter",
  "category": "Category",
  "tags": ["tag", "tag"],
  "receipt": {"stat": "", "sourceName": "", "sourceUrl": "", "notes": "", "image": "", "imageAlt": ""},
  "humanSheet": "1. Plain step\n2. Plain step",
  "skillMarkdownPath": "skills/plain-skill-name/SKILL.md",
  "benchmark": {"task": "", "beforeOutput": "", "afterOutput": "", "beforeScore": null, "afterScore": null,
                "attempts": null, "model": "", "setup": "", "humanCorrection": ""},
  "videos": {"youtube": "", "instagram": ""},
  "socialCardImage": ""
}
```

Rules the build follows:
- An empty URL renders no link or button.
- A null score shows "pending". Nothing is filled in for you.
- `receipt.image` only when the rights are clear.
- The Day number counts delivered days only. A missed or failed day pauses it.
- Each published day gets a 1200x630 social card at `days/<skillSlug>/og.png` (needs Pillow when building).
