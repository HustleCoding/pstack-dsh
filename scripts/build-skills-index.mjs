import { readdir, readFile, writeFile } from 'node:fs/promises'
import path from 'node:path'
import { fileURLToPath } from 'node:url'

const ROOT = fileURLToPath(new URL('../', import.meta.url))
const SKILLS = path.join(ROOT, 'skills')
const OUTPUT = path.join(ROOT, 'skills-index.json')

function unquote(value, file) {
  if (value.startsWith('"')) {
    try {
      return JSON.parse(value.replaceAll("\\'", "'"))
    } catch (error) {
      throw new Error(`${file}: description is not a valid double-quoted YAML scalar: ${error.message}`)
    }
  }
  if (value.startsWith("'")) {
    if (!value.endsWith("'")) throw new Error(`${file}: unterminated single-quoted description`)
    return value.slice(1, -1).replaceAll("''", "'")
  }
  return value
}

export function parseSkill(text, file) {
  if (!text.startsWith('---\n')) throw new Error(`${file}: missing opening frontmatter delimiter`)
  const end = text.indexOf('\n---\n', 4)
  if (end < 0) throw new Error(`${file}: missing closing frontmatter delimiter`)
  const fields = {}
  for (const line of text.slice(4, end).split('\n')) {
    const match = /^([a-z][a-z0-9-]*):\s*(.+)$/.exec(line)
    if (!match) throw new Error(`${file}: frontmatter must contain one-line name and description fields`)
    const [, key, raw] = match
    if (key !== 'name' && key !== 'description') {
      throw new Error(`${file}: unsupported frontmatter field ${key}`)
    }
    if (fields[key] !== undefined) throw new Error(`${file}: duplicate frontmatter field ${key}`)
    fields[key] = key === 'description' ? unquote(raw, file) : raw
  }
  if (!fields.name || !fields.description) throw new Error(`${file}: frontmatter requires name and description`)
  if (!/^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(fields.name)) throw new Error(`${file}: invalid skill name ${fields.name}`)
  return fields
}

async function main() {
  const directories = (await readdir(SKILLS, { withFileTypes: true }))
    .filter((entry) => entry.isDirectory())
    .map((entry) => entry.name)
    .sort()
  const entries = []
  for (const directory of directories) {
    const file = path.join(SKILLS, directory, 'SKILL.md')
    const fields = parseSkill(await readFile(file, 'utf8'), file)
    if (fields.name !== directory) {
      throw new Error(`${file}: frontmatter name ${fields.name} does not match directory ${directory}`)
    }
    entries.push({ name: fields.name, description: fields.description, path: `skills/${directory}/SKILL.md` })
  }
  await writeFile(OUTPUT, `${JSON.stringify(entries, null, 2)}\n`)
  console.log(`wrote ${entries.length} skills to ${path.relative(ROOT, OUTPUT)}`)
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  await main()
}
