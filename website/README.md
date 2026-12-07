# website

Static Vite site. build/project_data.py writes public/data.json from the validated cohort rows and claims.json; build/check_projection.py compares it back. tools/check_export.py checks a case export.

    npm ci
    npm run build      # data, then vite build into dist/
    npm run check      # projection check PASS
    npm run preview    # 127.0.0.1 only

SITE_BASE sets the base path (default ./). Design notes: UI-SPEC.md and UNSLOP_REVIEW.md.
