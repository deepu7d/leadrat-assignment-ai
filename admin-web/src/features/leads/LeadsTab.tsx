import { useState, useEffect } from 'react'
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/components/ui/table'
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogDescription } from '@/components/ui/dialog'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'
import { CRM_URL } from '@/lib/constants'
import { LoadingState } from '@/components/shared/LoadingState'
import { EmptyState } from '@/components/shared/EmptyState'
import { Pagination } from '@/components/shared/Pagination'

export function LeadsTab() {
  const [data, setData] = useState<{ items: any[], total: number, pages: number, page: number } | null>(null)
  const [loading, setLoading] = useState(true)
  const [page, setPage] = useState(1)
  const [selectedLead, setSelectedLead] = useState<any | null>(null)
  const [leadVisits, setLeadVisits] = useState<any[]>([])
  
  const fetchLeads = async (p: number) => {
    setLoading(true)
    try {
      const res = await fetch(`${CRM_URL}/leads?page=${p}&page_size=10&sort_by=created_at&sort_order=desc`)
      if (res.ok) setData(await res.json())
    } catch (e) {
      console.error(e)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { fetchLeads(page) }, [page])

  const fetchLeadVisits = async (leadId: string) => {
    try {
      const res = await fetch(`${CRM_URL}/site-visits?lead_id=${leadId}&paginate=false`)
      if (res.ok) {
        const json = await res.json()
        setLeadVisits(json.items || [])
      }
    } catch (e) { console.error(e) }
  }

  const handleStatusChange = async (leadId: string, newStatus: string) => {
    try {
      await fetch(`${CRM_URL}/leads/${leadId}`, {
        method: 'PATCH',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ status: newStatus })
      })
      fetchLeads(page)
      if (selectedLead && selectedLead.id === leadId) {
        setSelectedLead({ ...selectedLead, status: newStatus })
      }
    } catch (e) { console.error(e) }
  }

  const openLeadDetails = (lead: any) => {
    setSelectedLead(lead)
    fetchLeadVisits(lead.id)
  }

  if (loading && !data) return <LoadingState />

  return (
    <Card className="shadow-sm border-slate-200 rounded-xl overflow-hidden">
      <CardHeader className="bg-white border-b border-slate-100 px-6 py-5">
        <CardTitle className="text-lg font-semibold text-slate-800">Leads</CardTitle>
        <CardDescription className="text-slate-500 mt-1">Manage incoming queries and their status</CardDescription>
      </CardHeader>
      <CardContent className="p-0 bg-white">
        {!data?.items.length ? (
          <EmptyState message="No leads found." />
        ) : (
          <>
            <Table>
              <TableHeader className="bg-slate-50/80">
                <TableRow className="border-slate-100">
                  <TableHead className="font-medium text-slate-600 h-11">Name</TableHead>
                  <TableHead className="font-medium text-slate-600 h-11">Phone</TableHead>
                  <TableHead className="font-medium text-slate-600 h-11">Status</TableHead>
                  <TableHead className="font-medium text-slate-600 h-11">Interested In</TableHead>
                  <TableHead className="font-medium text-slate-600 h-11">Created</TableHead>
                  <TableHead className="text-right font-medium text-slate-600 h-11">Action</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {data.items.map(lead => (
                  <TableRow key={lead.id} className="hover:bg-slate-50/50 border-slate-100 transition-colors">
                    <TableCell className="font-medium text-slate-900">{lead.name}</TableCell>
                    <TableCell className="text-slate-600">{lead.phone_number}</TableCell>
                    <TableCell>
                      <Badge variant="outline" className={`font-medium ${lead.status === 'NEW' ? 'bg-blue-50 text-blue-700 border-blue-200' : lead.status === 'DROPPED' ? 'bg-red-50 text-red-700 border-red-200' : 'bg-slate-100 text-slate-700 border-slate-200'}`}>
                        {lead.status}
                      </Badge>
                    </TableCell>
                    <TableCell className="max-w-[200px] truncate text-slate-600">
                      {lead.interested_property ? lead.interested_property.name : '-'}
                    </TableCell>
                    <TableCell className="text-slate-500 text-sm">{new Date(lead.created_at).toLocaleDateString()}</TableCell>
                    <TableCell className="text-right">
                      <Button variant="ghost" size="sm" className="font-medium text-slate-600 hover:text-slate-900" onClick={() => openLeadDetails(lead)}>View</Button>
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
            <Pagination page={data.page} pages={data.pages} onPageChange={setPage} />
          </>
        )}
      </CardContent>

      <Dialog open={!!selectedLead} onOpenChange={(open) => !open && setSelectedLead(null)}>
        <DialogContent className="sm:max-w-[550px] gap-0 p-0 overflow-hidden border-slate-200 rounded-xl shadow-lg">
          {selectedLead && (
            <>
              <div className="bg-white px-6 py-5 border-b border-slate-100 flex items-start justify-between">
                <div>
                  <DialogTitle className="text-xl font-semibold text-slate-900">{selectedLead.name}</DialogTitle>
                  <DialogDescription className="mt-1.5 text-sm text-slate-500">
                    {selectedLead.phone_number} {selectedLead.email ? `• ${selectedLead.email}` : ''}
                  </DialogDescription>
                </div>
                <Select value={selectedLead.status} onValueChange={(v) => handleStatusChange(selectedLead.id, v)}>
                  <SelectTrigger className="w-[160px] h-9 text-sm font-medium bg-slate-50 border-slate-200 focus:ring-0">
                    <SelectValue placeholder="Status" />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="NEW">NEW</SelectItem>
                    <SelectItem value="CONTACTED">CONTACTED</SelectItem>
                    <SelectItem value="SITE_VISIT_DONE">SITE_VISIT_DONE</SelectItem>
                    <SelectItem value="SITE_VISIT_CANCELLED">SITE_VISIT_CANCELLED</SelectItem>
                    <SelectItem value="DROPPED">DROPPED</SelectItem>
                  </SelectContent>
                </Select>
              </div>
              <div className="p-6 space-y-8 bg-slate-50/30">
                <div>
                  <h4 className="text-sm font-semibold text-slate-900 mb-3 uppercase tracking-wide">Requirements & Notes</h4>
                  <div className="bg-white rounded-md p-4 text-sm whitespace-pre-wrap text-slate-700 border border-slate-200 shadow-sm min-h-[80px]">
                    {selectedLead.notes || <span className="text-slate-400 italic">No notes available.</span>}
                  </div>
                </div>
                
                <div>
                  <h4 className="text-sm font-semibold text-slate-900 mb-3 uppercase tracking-wide">Site Visits</h4>
                  {leadVisits.length === 0 ? (
                    <div className="text-sm text-slate-500 bg-white border border-slate-200 rounded-md p-4 shadow-sm">No site visits scheduled.</div>
                  ) : (
                    <div className="space-y-3">
                      {leadVisits.map((visit: any) => (
                        <div key={visit.id} className="flex items-center justify-between bg-white border border-slate-200 p-4 rounded-md shadow-sm">
                          <div>
                            <p className="font-semibold text-slate-900 text-sm mb-1">{new Date(visit.date).toLocaleString([], { dateStyle: 'medium', timeStyle: 'short' })}</p>
                            <p className="text-xs text-slate-600">Broker: {visit.broker?.name || 'Unknown'}</p>
                            {visit.property && <p className="text-xs text-slate-600">Property: {visit.property.name}</p>}
                          </div>
                          <Badge variant="outline" className={`font-medium ${visit.status === 'SCHEDULED' ? 'bg-blue-50 text-blue-700 border-blue-200' : visit.status === 'CANCELLED' ? 'bg-red-50 text-red-700 border-red-200' : 'bg-slate-100 text-slate-700 border-slate-200'}`}>
                            {visit.status}
                          </Badge>
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              </div>
            </>
          )}
        </DialogContent>
      </Dialog>
    </Card>
  )
}
