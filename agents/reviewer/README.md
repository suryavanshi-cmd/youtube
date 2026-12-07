# Reviewer agent (human gate)

**Job:** record a person's decision. Nothing is published without an `approved` review.

```bash
python -m agents jobs --state qc_passed          # what's waiting, with stills paths
python -m agents review --job <id> --approve --by Gaurav
python -m agents review --job <id> --reject --by Gaurav --note "wrong date in scene 2"
```

Checklist before approving:

- Watched the whole video with sound
- Every fact matches a cited source
- Text is spelled and shaped correctly (Devanagari too)
- Rights cover every visual, voice, font and music
- Synthetic/altered content disclosure decided
- Title and description are honest; audience setting correct

A rejected job goes back to `brief_ready` after you edit the brief and run it again.
