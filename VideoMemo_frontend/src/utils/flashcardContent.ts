// 与 /flashcards/generate 的输入上限保持一致。按 Unicode 码点截取，避免拆开代理对。
const limit = 12_000
const separator = '\n\n---\n\n'

export function buildFlashcardContent(notes: string[]): string {
  if (notes.length === 0) return ''
  const total = notes.reduce(
    (size, note) => size + note.length,
    separator.length * (notes.length - 1)
  )
  if (total <= limit) return notes.join(separator)

  // 超大合集也要为标题和正文预留空间，放不下时等距抽样并保留首尾。
  const capacity = Math.floor((limit + separator.length) / (64 + separator.length))
  const selected =
    notes.length <= capacity
      ? notes
      : Array.from(
          { length: capacity },
          (_, i) => notes[Math.round((i * (notes.length - 1)) / (capacity - 1))]
        )
  let remaining = limit - separator.length * (selected.length - 1)
  const parts = selected.map(note => Array.from(note.slice(0, limit * 2)).slice(0, limit))
  // 短笔记先按实际长度分配，剩余空间由较长的笔记共享。输出保持合集顺序。
  const order = parts.map((_, i) => i).sort((a, b) => parts[a].length - parts[b].length)
  order.forEach((index, i) => {
    const budget = Math.floor(remaining / (parts.length - i))
    parts[index] = parts[index].slice(0, budget)
    remaining -= parts[index].length
  })
  return parts.map(part => part.join('')).join(separator)
}
