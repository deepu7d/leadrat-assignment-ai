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
  
  // Filter states
  const [searchInput, setSearchInput] = useState('')
  const [statusInput, setStatusInput] = useState('ALL')
  const [activeFilters, setActiveFilters] = useState({ q: '', status: 'ALL' })

  const fetchVisits = async (p: number, filters: { q: string, status: string }) => {
    setLoading(true)
    try {
      let url = `${CRM_URL}/site-visits?page=${p}&page_size=10&sort_by=date&sort_order=desc`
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
    fetchVisits(page, activeFilters) 
  }, [page, activeFilters])

  const applyFilters = () => {
    setPage(1)
    setActiveFilters({ q: searchInput, status: statusInput })
  }

  return (
    <Card className="shadow-sm border-slate-200 rounded-xl overflow-hidden">
      <CardHeader className="bg-white border-b border-slate-100 px-6 py-5 flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <CardTitle className="text-lg font-semibold text-slate-800">Site Visits</CardTitle>
          <CardDescription className="text-slate-500 mt-1">All scheduled, completed and cancelled visits</CardDescription>
        </div>
        
        <div className="flex flex-col sm:flex-row items-center gap-3">
          <Input 
            placeholder="Search lead, broker, property..." 
            value={searchInput}
            onChange={(e) => setSearchInput(e.target.value)}
            className="w-full sm:w-64 h-9 bg-slate-50 border-slate-200 text-sm"
            onKeyDown={(e) => e.key === 'Enter' && applyFilters()}
          />
          <Select value={statusInput} onValueChange={(v) => setStatusInput(v || '')}>
            <SelectTrigger className="w-full sm:w-[160px] h-9 bg-slate-50 border-slate-200 text-sm">
              <SelectValue placeholder="Status" />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="ALL">All Status</SelectItem>
              <SelectItem value="SCHEDULED">Scheduled</SelectItem>
              <SelectItem value="COMPLETED">Completed</SelectItem>
              <SelectItem value="CANCELLED">Cancelled</SelectItem>
            </SelectContent>
          </Select>
          <Button onClick={applyFilters} size="sm" className="w-full sm:w-auto h-9 bg-slate-900 text-white">
            <Search className="w-4 h-4 mr-1.5" /> Search
          </Button>
        </div>
      </CardHeader>
      <CardContent className="p-0 bg-white">
        {loading && !data ? (
          <LoadingState />
        ) : !data?.items.length ? (
          <EmptyState message="No site visits found matching your criteria." />
        ) : (
          <>
            <Table>
              <TableHeader className="bg-slate-50/80">
                <TableRow className="border-slate-100">
                  <TableHead className="font-medium text-slate-600">Date & Time</TableHead>
                  <TableHead className="font-medium text-slate-600">Lead</TableHead>
                  <TableHead className="font-medium text-slate-600">Broker</TableHead>
                  <TableHead className="font-medium text-slate-600">Property</TableHead>
                  <TableHead className="text-right font-medium text-slate-600">Status</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {data.items.map(visit => (
                  <TableRow key={visit.id} className="hover:bg-slate-50/50 border-slate-100 transition-colors">
                    <TableCell className="font-medium text-slate-900">
                      {new Date(visit.date).toLocaleString([], { dateStyle: 'medium', timeStyle: 'short' })}
                    </TableCell>
                    <TableCell className="text-slate-700">{visit.lead?.name}</TableCell>
                    <TableCell className="text-slate-700">{visit.broker?.name}</TableCell>
                    <TableCell className="max-w-[200px] truncate text-slate-700">
                      {visit.property ? visit.property.name : '-'}
                    </TableCell>
                    <TableCell className="text-right">
                      <Badge variant="outline" className={`font-medium ${visit.status === 'SCHEDULED' ? 'bg-blue-50 text-blue-700 border-blue-200' : visit.status === 'CANCELLED' ? 'bg-red-50 text-red-700 border-red-200' : 'bg-slate-100 text-slate-700 border-slate-200'}`}>
                        {visit.status}
                      </Badge>
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
            <Pagination page={data.page} pages={data.pages} onPageChange={setPage} />
          </>
        )}
      </CardContent>
    </Card>
  )
}
