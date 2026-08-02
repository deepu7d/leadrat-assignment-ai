import { Button } from '@/components/ui/button'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'

interface PaginationProps {
  page: number;
  pages: number;
  onPageChange: (p: number) => void;
  pageSize?: number;
  onPageSizeChange?: (size: number) => void;
  pageSizeOptions?: number[];
}

export function Pagination({ page, pages, onPageChange, pageSize = 10, onPageSizeChange, pageSizeOptions = [10, 20, 50, 100] }: PaginationProps) {
  const displayPages = Math.max(1, pages);
  return (
    <div className="flex items-center justify-between px-6 py-4 border-t border-border bg-muted/50 rounded-b-xl">
      <div className="flex items-center gap-4">
        <p className="text-sm text-muted-foreground font-medium">Page {page} of {displayPages}</p>
        {onPageSizeChange && (
          <div className="flex items-center gap-2">
            <p className="text-sm text-muted-foreground font-medium">Rows per page:</p>
            <Select value={pageSize.toString()} onValueChange={(v) => onPageSizeChange(Number(v))}>
              <SelectTrigger className="h-8 w-[70px] text-xs">
                <SelectValue placeholder={pageSize.toString()} />
              </SelectTrigger>
              <SelectContent>
                {pageSizeOptions.map((size) => (
                  <SelectItem key={size} value={size.toString()}>
                    {size}
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>
          </div>
        )}
      </div>
      <div className="flex gap-2">
        <Button variant="outline" size="sm" className="bg-card" disabled={page <= 1} onClick={() => onPageChange(page - 1)}>Previous</Button>
        <Button variant="outline" size="sm" className="bg-card" disabled={page >= displayPages} onClick={() => onPageChange(page + 1)}>Next</Button>
      </div>
    </div>
  )
}
