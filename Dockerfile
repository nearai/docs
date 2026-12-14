# syntax=docker/dockerfile:1
FROM node:24-bookworm-slim

RUN npm install --global --ignore-scripts mint@4.2.1200 && npm cache clean --force

WORKDIR /home/node/dist
COPY docs.json favicon.svg index.mdx style.css ./
COPY api-reference/ api-reference/
COPY cloud/ cloud/
COPY images/ images/
COPY logo/ logo/

# Apply preview settings only to the copies in this image.
RUN node <<'JS'
const { writeFileSync } = require('node:fs');
const config = require('./docs.json');
config.seo ??= {};
config.seo.metatags ??= {};
config.seo.metatags.robots = 'noindex, nofollow';
writeFileSync('docs.json', JSON.stringify(config));

// Without a summary, the detail and list pages share the same route.
const spec = require('./api-reference/openapi.json');
const detail = spec.paths['/v1/organizations/{org_id}/credit/transfers/{id}']?.get;
if (detail && !detail.summary) {
  detail.summary = 'Get credit transfer by ID';
  writeFileSync('api-reference/openapi.json', JSON.stringify(spec));
}
JS

USER node
CMD ["sh", "-c", "exec mint dev --host --no-open --telemetry=false --port \"${PORT:-3000}\""]
