import assert from 'node:assert/strict'
import { readFile } from 'node:fs/promises'
import path from 'node:path'
import test from 'node:test'
import { fileURLToPath } from 'node:url'

import { apply } from '../index.js'
import { parseSkill } from '../scripts/build-skills-index.mjs'

const ROOT = fileURLToPath(new URL('../', import.meta.url))
const index = JSON.parse(await readFile(new URL('../skills-index.json', import.meta.url), 'utf8'))

function loadProvider() {
  let provider
  const ctx = {
    skills: {
      registerProvider(create) {
        provider = create({ signal: new AbortController().signal, invalidate() {} })
        return () => {}
      },
    },
  }
  apply(ctx)
  return provider
}

test('package is a DSH bundle with a generated skill catalog', async () => {
  const manifest = JSON.parse(await readFile(new URL('../package.json', import.meta.url), 'utf8'))
  assert.equal(manifest.name, '@hustlecoding/pstack-dsh')
  assert.equal(manifest.type, 'module')
  assert.match(manifest.engines.dsh, /^\^0\.3\.0-rc\.2$/)
  assert.equal(manifest.dsh.bundle.patch, './cordis.patch.yml')
  assert.ok(manifest.files.includes('skills'))
  assert.ok(manifest.files.includes('skills-index.json'))
  assert.ok(manifest.files.includes('index.js'))
  assert.ok(manifest.files.includes('config.example.md'))
  assert.ok(manifest.files.includes('docs'))
  assert.equal(index.length, 59)
  assert.equal(new Set(index.map((entry) => entry.name)).size, index.length)
})

test('display metadata and icon are packaged', async () => {
  const manifest = JSON.parse(await readFile(new URL('../package.json', import.meta.url), 'utf8'))
  assert.equal(manifest.exports['./icon'], './icon.svg')
  for (const locale of ['en', 'zh']) {
    const meta = JSON.parse(await readFile(new URL(`../locale/${locale}.json`, import.meta.url), 'utf8'))
    assert.ok(meta.meta.title.length > 0)
    assert.ok(meta.meta.description.length > 0)
  }
  const icon = await readFile(new URL('../icon.svg', import.meta.url), 'utf8')
  assert.match(icon, /^<svg\b/)
  assert.match(icon, /width="36" height="36" viewBox="0 0 36 36"/)
})

test('the provider lists every indexed skill and loads its body', async () => {
  const provider = loadProvider()
  assert.equal(provider.name, 'pstack-dsh')
  const candidates = await provider.list({})
  assert.equal(candidates.length, index.length)
  assert.deepEqual(
    candidates.map((candidate) => candidate.name).sort(),
    index.map((entry) => entry.name).sort(),
  )
  for (const candidate of candidates) {
    assert.equal(candidate.provider, 'pstack-dsh')
    assert.equal(candidate.source, 'bundled')
    assert.equal(candidate.rank, 600)
    assert.deepEqual(candidate.invocation, { modelInvocable: true, userInvocable: true })
    assert.equal(candidate.resourceBase.kind, 'directory')
    assert.equal(candidate.resourceBase.path, path.dirname(candidate.path))
    assert.ok(candidate.path.startsWith(path.join(ROOT, 'skills')))
  }

  for (const candidate of candidates) {
    const loaded = await provider.get(candidate, {})
    assert.ok(loaded)
    assert.equal(loaded.name, candidate.name)
    assert.equal(loaded.description, candidate.description)
    assert.equal(loaded.provider, 'pstack-dsh')
    assert.ok(loaded.content.length > 0)
    assert.equal(loaded.content.startsWith('---\n'), false)
  }
})

test('skill files use the indexed name and a one-line description frontmatter', async () => {
  for (const entry of index) {
    const file = path.join(ROOT, entry.path)
    const fields = parseSkill(await readFile(file, 'utf8'), file)
    assert.equal(fields.name, entry.name)
    assert.equal(fields.description, entry.description)
    assert.ok(fields.name.length > 0)
    assert.ok(fields.description.length > 0)
  }
})

test('a missing skill file is reported as absent', async () => {
  const provider = loadProvider()
  const [candidate] = await provider.list({})
  const missing = await provider.get({ ...candidate, locator: 'skills/missing/SKILL.md' }, {})
  assert.equal(missing, undefined)
})
