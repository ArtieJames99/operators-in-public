# Operators in Public website

Static site for [@operatorsinpublic](https://www.instagram.com/operatorsinpublic/) (Instagram and YouTube): free five-step skills drawn from real operator stories.

- `index.html`, `skills/<name>/` and `assets/` are the site, served by GitHub Pages.
- `plans/*.md` are the source text for each skill.
- `tools/build.py` rebuilds the pages from `plans/`:

```
python3 tools/build.py plans .
```

Look: colors from the channel logo (navy, teal, amber) and the dark glass-panel style of the breakdown videos, with an orange accent.
