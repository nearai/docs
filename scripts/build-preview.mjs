import {
  cpSync,
  mkdtempSync,
  readFileSync,
  renameSync,
  rmSync,
  writeFileSync,
} from 'node:fs';
import { join } from 'node:path';

const content = [
  'api-reference',
  'cloud',
  'favicon.svg',
  'images',
  'index.mdx',
  'logo',
  'style.css',
];
const staging = mkdtempSync('.preview-');

try {
  for (const entry of content) {
    cpSync(entry, join(staging, entry), { recursive: true });
  }

  const config = JSON.parse(readFileSync('docs.json', 'utf8'));
  config.seo ??= {};
  config.seo.metatags ??= {};
  config.seo.metatags.robots = 'noindex, nofollow';
  writeFileSync(join(staging, 'docs.json'), JSON.stringify(config, null, 2));

  // Give the detail page a distinct slug from the list page in the preview.
  const specPath = join(staging, 'api-reference/openapi.json');
  const spec = JSON.parse(readFileSync(specPath, 'utf8'));
  const detail = spec.paths['/v1/organizations/{org_id}/credit/transfers/{id}']?.get;
  if (detail && !detail.summary) {
    detail.summary = 'Get credit transfer by ID';
    writeFileSync(specPath, JSON.stringify(spec, null, 2));
  }

  rmSync('dist', { recursive: true, force: true });
  renameSync(staging, 'dist');
} finally {
  rmSync(staging, { recursive: true, force: true });
}
