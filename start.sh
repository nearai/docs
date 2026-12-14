#!/bin/sh
set -eu

# Keep hosted previews out of search results.
if [ -n "${RAILWAY_ENVIRONMENT_ID:-}" ]; then
  node <<'JS'
const docs = require('./docs.json');
docs.seo ??= {};
docs.seo.metatags ??= {};
docs.seo.metatags.robots = 'noindex, nofollow';
require('node:fs').writeFileSync('docs.json', JSON.stringify(docs));
JS
fi

export MINTLIFY_TELEMETRY_DISABLED=1
exec ./node_modules/.bin/mint dev --host --no-open --port "${PORT:-3000}"
