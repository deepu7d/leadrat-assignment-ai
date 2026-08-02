import { useState, useEffect } from 'react'
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/components/ui/table'
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'
import { CRM_URL } from '@/lib/constants'
import { LoadingState } from '@/components/shared/LoadingState'
import { EmptyState } from '@/components/shared/EmptyState'
import { Pagination } from '@/components/shared/Pagination'
import { Search } from 'lucide-react'

export function SiteVisitsTab() {
  const [data, setData] = useState<{ items: any[], total: number, pages: number, page: number } | null>(null)
  const [loading, setLoading] = useState(true)
  const [page, setPage] = useState(1)
  const [pageSize, setPageSize] = useState(10)
  
  // Filter states
  const [searchInput, setSearchInput] = useState('')
  const [statusInput, setStatusInput] = useState('ALL')
  const [activeFilters, setActiveFilters] = useState({ q: '', status: 'ALL' })

  const fetchVisits = async (p: number, ps: number, filters: { q: string, status: string }) => {
    setLoading(true)
    try {
      let url = `${CRM_URL}/site-visits?page=${p}&page_size=${ps}&sort_by=date&sort_order=desc`
      if (filters.q) url += `&q=${encodeURIComponent(filters.q)}`
      if (filters.status && filters.status !== 'ALL') url += `&status=${filters.status}`
      
      const res = await fetch(url)
      if (res.ok) setData(await res.json())
    } catch (e) {
      console.error(e)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { 
    fetchVisits(page, pageSize, activeFilters) 
  }, [page, pageSize, activeFilters])

  const applyFilters = () => {
    setPage(1)
    setActiveFilters({ q: searchInput, status: statusInput })
  }

  return (
    <Card className="shadow-sm border-border rounded-xl overflow-hidden">
      <CardHeader className="bg-card border-b border-border px-6 py-5 flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <CardTitle className="text-lg font-semibold text-foreground">Site Visits</CardTitle>
          <CardDescription className="text-muted-foreground mt-1">All scheduled, completed and cancelled visits</CardDescription>
        </div>
        
        <div className="flex flex-col sm:flex-row items-center gap-3">
          <Input 
            placeholder="Search lead, broker, property..." 
            value={searchInput}
            onChange={(e) => setSearchInput(e.target.value)}
            className="w-full sm:w-64 h-9 bg-muted border-border text-sm"
            onKeyDown={(e) => e.key === 'Enter' && applyFilters()}
          />
          <Select value={statusInput} onValueChange={(v) => setStatusInput(v || '')}>
            <SelectTrigger className="w-full sm:w-[160px] h-9 bg-muted border-border text-sm">
              <SelectValue placeholder="Status" />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="ALL">All Status</SelectItem>
              <SelectItem value="SCHEDULED">Scheduled</SelectItem>
              <SelectItem value="COMPLETED">Completed</SelectItem>
              <SelectItem value="CANCELLED">Cancelled</SelectItem>
            </SelectContent>
          </Select>
          <Button onClick={applyFilters} size="sm" className="w-full sm:w-auto h-9 bg-primary text-primary-foreground">
            <Search className="w-4 h-4 mr-1.5" /> Search
          </Button>
        </div>
      </CardHeader>
      <CardContent className="p-0 bg-card">
        {loading && !data ? (
          <LoadingState />
        ) : !data?.items.length ? (
          <EmptyState message="No site visits found matching your criteria." />
        ) : (
          <>
            <Table>
              <TableHeader className="bg-muted/80">
                <TableRow className="border-border">
                  <TableHead className="font-medium text-muted-foreground">Date & Time</TableHead>
                  <TableHead className="font-medium text-muted-foreground">Lead</TableHead>
                  <TableHead className="font-medium text-muted-foreground">Broker</TableHead>
                  <TableHead className="font-medium text-muted-foreground">Property</TableHead>
                  <TableHead className="text-right font-medium text-muted-foreground">Status</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {data.items.map(visit => (
                  <TableRow key={visit.id} className="hover:bg-muted/50 border-border transition-colors">
                    <TableCell className="font-medium text-foreground">
                      {new Date(visit.date).toLocaleString([], { dateStyle: 'medium', timeStyle: 'short' })}
                    </TableCell>
                    <TableCell className="text-foreground">{visit.lead?.name}</TableCell>
                    <TableCell className="text-foreground">{visit.broker?.name}</TableCell>
                    <TableCell className="max-w-[200px] truncate text-foreground">
                      {visit.property ? visit.property.name : '-'}
                    </TableCell>
                    <TableCell className="text-right">
                      <Badge variant="outline" className={`font-medium ${visit.status === 'SCHEDULED' ? 'bg-blue-50 text-blue-700 border-blue-200' : visit.status === 'CANCELLED' ? 'bg-red-50 text-red-700 border-red-200' : 'bg-muted text-foreground border-border'}`}>
                        {visit.status}
                      </Badge>
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
            <Pagination page={data.page} pages={data.pages} onPageChange={setPage} pageSize={pageSize} onPageSizeChange={(newSize) => { setPageSize(newSize); setPage(1); }} pageSizeOptions={[10, 25, 50, 100]} />
          </>
        )}
      </CardContent>
    </Card>
  )
}
