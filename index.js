import { readFile } from 'node:fs/promises'
import path from 'node:path'
import { fileURLToPath } from 'node:url'

const PACKAGE_ROOT = fileURLToPath(new URL('.', import.meta.url))
const INDEX_PATH = fileURLToPath(new URL('./skills-index.json', import.meta.url))
const PROVIDER_NAME = 'pstack-dsh'

export const inject = ['skills']

function stripFrontmatter(text) {
  if (!text.startsWith('---\n')) return text
  const end = text.indexOf('\n---\n', 4)
  if (end < 0) return text
  return text.slice(end + 5)
}

export function apply(ctx) {
  let entries
  const readIndex = async () => {
    entries ??= JSON.parse(await readFile(INDEX_PATH, 'utf8'))
    return entries
  }

  ctx.skills.registerProvider(() => ({
    name: PROVIDER_NAME,

    async list(options) {
      options.signal?.throwIfAborted()
      const indexed = await readIndex()
      options.signal?.throwIfAborted()
      return indexed.map((entry) => {
        const absolute = path.join(PACKAGE_ROOT, entry.path)
        return {
          name: entry.name,
          description: entry.description,
          invocation: { modelInvocable: true, userInvocable: true },
          provider: PROVIDER_NAME,
          source: 'bundled',
          rank: 600,
          locator: entry.path,
          resourceBase: { kind: 'directory', path: path.dirname(absolute) },
          path: absolute,
        }
      })
    },

    async get(candidate, options) {
      options.signal?.throwIfAborted()
      const absolute = path.join(PACKAGE_ROOT, candidate.locator)
      let text
      try {
        text = await readFile(absolute, { encoding: 'utf8', signal: options.signal })
      } catch (error) {
        if (error?.code === 'ENOENT') return undefined
        throw error
      }
      return {
        name: candidate.name,
        description: candidate.description,
        invocation: candidate.invocation,
        provider: PROVIDER_NAME,
        source: candidate.source,
        resourceBase: candidate.resourceBase,
        path: candidate.path,
        content: stripFrontmatter(text).trim(),
      }
    },
  }))
}
