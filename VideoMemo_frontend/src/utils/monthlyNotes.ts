import type { Task } from '@/store/taskStore'

export function localMonth(date: Date): number {
  return date.getFullYear() * 12 + date.getMonth()
}

export function countMonthlyNotes(
  tasks: Pick<Task, 'status' | 'createdAt' | 'completedAt'>[],
  month: number
): number {
  return tasks.filter(
    task =>
      task.status === 'SUCCESS' &&
      localMonth(new Date(task.completedAt || task.createdAt)) === month
  ).length
}
