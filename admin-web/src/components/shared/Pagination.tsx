import { Button } from '@/components/ui/button'

export function Pagination({ page, pages, onPageChange }: { page: number, pages: number, onPageChange: (p: number) => void }) {
  const displayPages = Math.max(1, pages);
  return (
    <div className="flex items-center justify-between px-6 py-4 border-t border-slate-100 bg-slate-50/50 rounded-b-xl">
      <p className="text-sm text-slate-500 font-medium">Page {page} of {displayPages}</p>
      <div className="flex gap-2">
        <Button variant="outline" size="sm" className="bg-white" disabled={page <= 1} onClick={() => onPageChange(page - 1)}>Previous</Button>
        <Button variant="outline" size="sm" className="bg-white" disabled={page >= displayPages} onClick={() => onPageChange(page + 1)}>Next</Button>
      </div>
    </div>
  )
}
