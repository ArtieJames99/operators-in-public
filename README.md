# Operators in Public website

**Day X of training AI from successful businesses.** One true story. One lesson. One free AI skill.

Static GitHub Pages site for [@operatorsinpublic](https://www.instagram.com/operatorsinpublic/) on Instagram and YouTube.

## Pages
- Home: series, current day, latest skill, skill-stack count, benchmark vs Day 0, latest days, how it works, honesty note, email placeholder
- `days/`: skill library with search and filters (works without JavaScript; search is an extra)
- `days/<skill>/`: one page per published day with receipt, plain-English sheet, SKILL.md (copy and download), benchmark before/after and skill stack
- `scoreboard/`: Day 0 baseline, weekly scores, tasks, rubric, model and setup
- `about/`: mission, what training means, honesty rules
- `plans/`: the six earlier five-step plans (not part of the Day count)

## Add a day
See `content/README.md`. Add one JSON file and one SKILL.md, then run:

```
python3 tools/build.py
```

Only `published` days are built. Empty URLs and missing scores never render as links or numbers.
`data/site.json` holds the base URL and the email and analytics placeholders (both off).

## Look
Deal-Room Glass: slate black #0B0D10, smoked glass, white, muted #A7ADB8, hairlines, one Signal orange #FF5C1A accent, Inter headlines and mono labels.
