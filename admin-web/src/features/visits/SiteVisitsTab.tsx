import { useState, useEffect } from 'react'
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/components/ui/table'
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { CRM_URL } from '@/lib/constants'
import { LoadingState } from '@/components/shared/LoadingState'
import { EmptyState } from '@/components/shared/EmptyState'
import { Pagination } from '@/components/shared/Pagination'

export function SiteVisitsTab() {
  const [data, setData] = useState<{ items: any[], total: number, pages: number, page: number } | null>(null)
  const [loading, setLoading] = useState(true)
  const [page, setPage] = useState(1)
  
  const fetchVisits = async (p: number) => {
    setLoading(true)
    try {
      const res = await fetch(`${CRM_URL}/site-visits?page=${p}&page_size=10&sort_by=date&sort_order=desc`)
      if (res.ok) setData(await res.json())
    } catch (e) {
      console.error(e)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { fetchVisits(page) }, [page])

  if (loading && !data) return <LoadingState />

  return (
    <Card className="shadow-sm border-slate-200 rounded-xl overflow-hidden">
      <CardHeader className="bg-white border-b border-slate-100 px-6 py-5">
        <CardTitle className="text-lg font-semibold text-slate-800">Site Visits</CardTitle>
        <CardDescription className="text-slate-500 mt-1">All scheduled, completed and cancelled visits</CardDescription>
      </CardHeader>
      <CardContent className="p-0 bg-white">
        {!data?.items.length ? (
          <EmptyState message="No site visits found." />
        ) : (
          <>
            <Table>
              <TableHeader className="bg-slate-50/80">
                <TableRow className="border-slate-100">
                  <TableHead className="font-medium text-slate-600 h-11">Date & Time</TableHead>
                  <TableHead className="font-medium text-slate-600 h-11">Lead</TableHead>
                  <TableHead className="font-medium text-slate-600 h-11">Broker</TableHead>
                  <TableHead className="font-medium text-slate-600 h-11">Property</TableHead>
                  <TableHead className="text-right font-medium text-slate-600 h-11">Status</TableHead>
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
