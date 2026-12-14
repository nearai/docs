import { execFileSync } from 'node:child_process'
import {
  cpSync,
  mkdirSync,
  mkdtempSync,
  readFileSync,
  renameSync,
  rmSync,
  writeFileSync,
} from 'node:fs'
import { dirname, join, resolve } from 'node:path'
import { micromark } from 'micromark'

function slug(text) {
  return text.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '')
}

// The preview sidebar and pagination only follow explicit page entries.
function includeGroupRoots(groups = []) {
  for (const group of groups) {
    if (!Array.isArray(group.pages)) continue

    if (group.root && !group.pages.includes(group.root)) {
      group.pages.unshift(group.root)
    }
    includeGroupRoots(group.pages)
  }
}

// The renderer reads unions from anyOf and looks for items on the array
// branch. Keep shared constraints and annotations on the enclosing schema.
function expandTypeUnion(_key, value) {
  if (!Array.isArray(value?.type) || value.anyOf) return value

  const { type: types, items, ...schema } = value
  schema.anyOf = types.map(type => type === 'array' ? { type, items } : { type })
  return schema
}

// The preview renderer expects page paths in the sidebar. Generate a page for
// each operation in the configured order, keeping the original guides in place.
function prepareReference(tab, root) {
  const specPath = join(root, tab.openapi.source ?? tab.openapi)
  const spec = JSON.parse(readFileSync(specPath, 'utf8'), expandTypeUnion)
  writeFileSync(specPath, JSON.stringify(spec))

  const prefix = slug(tab.openapi.directory ?? tab.tab)

  for (const group of tab.groups) {
    group.pages = group.pages.map(page => {
      if (typeof page !== 'string' || !/^[A-Z]+ \//.test(page)) return page

      const [method, path] = page.split(' ')
      const operation = spec.paths[path]?.[method.toLowerCase()]
      if (!operation) throw new Error(`Unknown operation in ${tab.tab}: ${page}`)

      const title = operation.summary || operation.operationId || page
      const route = [prefix, slug(group.group), slug(title)].join('/')
      const file = join(root, route + '.mdx')

      mkdirSync(dirname(file), { recursive: true })
      const frontmatter = [
        '---',
        `title: ${JSON.stringify(title)}`,
        `openapi: ${JSON.stringify(page)}`,
        '---',
        '',
      ].join('\n')

      writeFileSync(file, frontmatter, { flag: 'wx' })

      return route
    })
  }
}

const config = JSON.parse(readFileSync('docs.json', 'utf8'))
const root = mkdtempSync('.preview-')

try {
  for (const path of ['api-reference', 'cloud', 'favicon.svg', 'images', 'index.mdx', 'logo', 'style.css']) {
    cpSync(path, join(root, path), { recursive: true })
  }

  if (config.banner?.content) {
    // The banner expects inline HTML.
    config.banner.content = micromark(config.banner.content).replace(/^<p>|<\/p>$/g, '')
  }

  for (const tab of config.navigation.tabs) {
    includeGroupRoots(tab.groups)
    if (tab.openapi) prepareReference(tab, root)
  }
  writeFileSync(join(root, 'docs.json'), JSON.stringify(config))

  execFileSync(resolve('node_modules/.bin/tangly'), ['build', '--adapter', 'static'], {
    cwd: root,
    env: { ...process.env, CHOKIDAR_USEPOLLING: '1' },
    stdio: 'inherit',
  })

  rmSync('dist', { recursive: true, force: true })
  renameSync(join(root, 'dist'), 'dist')
} finally {
  rmSync(root, { recursive: true, force: true })
}
