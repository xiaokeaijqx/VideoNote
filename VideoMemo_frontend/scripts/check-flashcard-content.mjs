import assert from 'node:assert/strict'
import { readFile } from 'node:fs/promises'
import ts from 'typescript'

const source = await readFile(new URL('../src/utils/flashcardContent.ts', import.meta.url), 'utf8')
const { outputText: code } = ts.transpileModule(source, {
  compilerOptions: {
    module: ts.ModuleKind.ESNext,
    target: ts.ScriptTarget.ES2020,
  },
})

const moduleUrl = `data:text/javascript;charset=utf-8,${encodeURIComponent(code)}`
const { buildFlashcardContent } = await import(moduleUrl)

const sep = '\n\n---\n\n'
assert.equal(buildFlashcardContent([]), '')
assert.equal(buildFlashcardContent(['one', 'two']), `one${sep}two`)
const long = '长'.repeat(14_000)
const result = buildFlashcardContent([long, 'short', '😀'.repeat(10_000), 'last'])
assert.equal(Array.from(result).length, 12_000)
const parts = result.split(sep)
assert.equal(parts[1], 'short')
assert.equal(parts[3], 'last')
assert.ok(Math.abs(parts[0].length - Array.from(parts[2]).length) <= 1)
assert.ok(/^😀+$/u.test(parts[2]))
assert.equal(buildFlashcardContent([long]), long.slice(0, 12_000))
const huge = buildFlashcardContent(['a', ...Array(2000).fill('b'), 'z'])
assert.ok(huge.length <= 12_000 && huge.startsWith('a') && huge.endsWith('z'))
