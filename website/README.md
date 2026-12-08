# website

Static site built with Vite and TypeScript. build/project_data.py projects claims.json, results/eval and build/texts.json into public/data.json; build/check_projection.py recomputes every number in the built data from the raw JSONL; tools/check_export.py checks an exported case against the data.

```
npm ci
npm run build
npm run check
npm run preview
```

SITE_BASE sets the base path (default `./`). The design is described in UI-SPEC.md.
