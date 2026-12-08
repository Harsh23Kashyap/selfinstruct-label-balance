# website

Static site for this study (Vite and TypeScript). `build/project_data.py` builds dist/data.json from claims.json and results/; `build/check_projection.py` compares it back; `tools/check_export.py` checks an exported comparison file.

```
npm ci
npm run build
npm run check
npm run preview
```

Set `SITE_BASE` to the path the host serves the site under before building (default `./`).
