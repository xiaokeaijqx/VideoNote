import assert from 'node:assert/strict'
import { readFile } from 'node:fs/promises'
import ts from 'typescript'

const source = await readFile(new URL('../src/utils/monthlyNotes.ts', import.meta.url), 'utf8')
const { outputText: code } = ts.transpileModule(source, {
  compilerOptions: {
    module: ts.ModuleKind.ESNext,
    target: ts.ScriptTarget.ES2020,
  },
})

const moduleUrl = `data:text/javascript;charset=utf-8,${encodeURIComponent(code)}`
const { countMonthlyNotes, localMonth } = await import(moduleUrl)

const jan = localMonth(new Date(2025, 0, 1))
const before = new Date(2024, 11, 31, 23, 59).toISOString()
const after = new Date(2025, 0, 1, 0, 1).toISOString()
const success = { status: 'SUCCESS', createdAt: after }
assert.equal(countMonthlyNotes([], jan), 0)
assert.equal(countMonthlyNotes([success], jan), 1)
assert.equal(countMonthlyNotes([{ ...success, createdAt: before, completedAt: after }], jan), 1)
assert.equal(countMonthlyNotes([{ ...success, completedAt: before }], jan), 0)
assert.equal(countMonthlyNotes([{ ...success, createdAt: 'invalid' }], jan), 0)
assert.equal(countMonthlyNotes([{ ...success, createdAt: new Date(2024, 0, 3).toISOString() }], jan), 0)
for (const status of ['FAILED', 'PENDING', 'SUMMARIZING']) {
  assert.equal(countMonthlyNotes([{ ...success, status }], jan), 0)
}
