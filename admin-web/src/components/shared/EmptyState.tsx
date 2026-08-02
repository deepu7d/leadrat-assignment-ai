export function EmptyState({ message }: { message: string }) {
  return (
    <div className="flex items-center justify-center py-16 text-slate-500 text-sm font-medium bg-slate-50/50 rounded-lg border border-dashed border-slate-200 m-4">
      {message}
    </div>
  )
}
