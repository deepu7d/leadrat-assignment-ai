import { useState, useEffect } from 'react'
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/components/ui/table'
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogDescription } from '@/components/ui/dialog'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'
import { Input } from '@/components/ui/input'
import { CRM_URL } from '@/lib/constants'
import { LoadingState } from '@/components/shared/LoadingState'
import { EmptyState } from '@/components/shared/EmptyState'
import { Pagination } from '@/components/shared/Pagination'
import { Search } from 'lucide-react'

export function LeadsTab() {
  const [data, setData] = useState<{ items: any[], total: number, pages: number, page: number } | null>(null)
  const [loading, setLoading] = useState(true)
  const [page, setPage] = useState(1)
  const [pageSize, setPageSize] = useState(10)
  const [selectedLead, setSelectedLead] = useState<any | null>(null)
  const [leadVisits, setLeadVisits] = useState<any[]>([])
  
  // Filter states
  const [searchInput, setSearchInput] = useState('')
  const [statusInput, setStatusInput] = useState('ALL')
  const [activeFilters, setActiveFilters] = useState({ q: '', status: 'ALL' })

  const fetchLeads = async (p: number, ps: number, filters: { q: string, status: string }) => {
    setLoading(true)
    try {
      let url = `${CRM_URL}/leads?page=${p}&page_size=${ps}&sort_by=created_at&sort_order=desc`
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
    fetchLeads(page, pageSize, activeFilters) 
  }, [page, pageSize, activeFilters])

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
      // Refresh current page
      fetchLeads(page, pageSize, activeFilters)
      if (selectedLead && selectedLead.id === leadId) {
        setSelectedLead({ ...selectedLead, status: newStatus })
      }
    } catch (e) { console.error(e) }
  }

  const openLeadDetails = (lead: any) => {
    setSelectedLead(lead)
    fetchLeadVisits(lead.id)
  }

  const applyFilters = () => {
    setPage(1)
    setActiveFilters({ q: searchInput, status: statusInput })
  }

  return (
    <Card className="shadow-sm border-border rounded-xl overflow-hidden">
      <CardHeader className="bg-card border-b border-border px-6 py-5 flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <CardTitle className="text-lg font-semibold text-foreground">Leads</CardTitle>
          <CardDescription className="text-muted-foreground mt-1">Manage incoming queries and their status</CardDescription>
        </div>
        
        <div className="flex flex-col sm:flex-row items-center gap-3">
          <Input 
            placeholder="Search name, phone, email..." 
            value={searchInput}
            onChange={(e) => setSearchInput(e.target.value)}
            className="w-full sm:w-64 h-9 bg-muted border-border text-sm"
            onKeyDown={(e) => e.key === 'Enter' && applyFilters()}
          />
          <Select value={statusInput} onValueChange={(v) => setStatusInput(v || '')}>
            <SelectTrigger className="w-full sm:w-36 h-9 bg-muted border-border text-sm">
              <SelectValue placeholder="Status" />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="ALL">All Status</SelectItem>
              <SelectItem value="NEW">New</SelectItem>
              <SelectItem value="CONTACTED">Contacted</SelectItem>
              <SelectItem value="SITE_VISIT_DONE">Visit Done</SelectItem>
              <SelectItem value="SITE_VISIT_CANCELLED">Visit Cancelled</SelectItem>
              <SelectItem value="DROPPED">Dropped</SelectItem>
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
          <EmptyState message="No leads found matching your criteria." />
        ) : (
          <>
            <Table>
              <TableHeader className="bg-muted/80">
                <TableRow className="border-border">
                  <TableHead className="font-medium text-muted-foreground h-11">Name</TableHead>
                  <TableHead className="font-medium text-muted-foreground h-11">Phone</TableHead>
                  <TableHead className="font-medium text-muted-foreground h-11">Status</TableHead>
                  <TableHead className="font-medium text-muted-foreground h-11">Interested In</TableHead>
                  <TableHead className="font-medium text-muted-foreground h-11">Created</TableHead>
                  <TableHead className="text-right font-medium text-muted-foreground h-11">Action</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {data.items.map(lead => (
                  <TableRow key={lead.id} className="hover:bg-muted/50 border-border transition-colors">
                    <TableCell className="font-medium text-foreground">{lead.name}</TableCell>
                    <TableCell className="text-muted-foreground">{lead.phone_number}</TableCell>
                    <TableCell>
                      <Badge variant="outline" className={`font-medium ${lead.status === 'NEW' ? 'bg-blue-50 text-blue-700 border-blue-200' : lead.status === 'DROPPED' ? 'bg-red-50 text-red-700 border-red-200' : 'bg-muted text-foreground border-border'}`}>
                        {lead.status}
                      </Badge>
                    </TableCell>
                    <TableCell className="max-w-[200px] truncate text-muted-foreground">
                      {lead.interested_property ? lead.interested_property.name : '-'}
                    </TableCell>
                    <TableCell className="text-muted-foreground text-sm">{new Date(lead.created_at).toLocaleDateString()}</TableCell>
                    <TableCell className="text-right">
                      <Button variant="ghost" size="sm" className="font-medium text-muted-foreground hover:text-foreground" onClick={() => openLeadDetails(lead)}>View</Button>
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
            <Pagination page={data.page} pages={data.pages} onPageChange={setPage} pageSize={pageSize} onPageSizeChange={(newSize) => { setPageSize(newSize); setPage(1); }} pageSizeOptions={[10, 25, 50, 100]} />
          </>
        )}
      </CardContent>

      <Dialog open={!!selectedLead} onOpenChange={(open) => !open && setSelectedLead(null)}>
        <DialogContent className="sm:max-w-[550px] gap-0 p-0 overflow-hidden border-border rounded-xl shadow-lg">
          {selectedLead && (
            <>
              <div className="bg-card px-6 py-5 border-b border-border flex items-start justify-between">
                <div>
                  <DialogTitle className="text-xl font-semibold text-foreground">{selectedLead.name}</DialogTitle>
                  <DialogDescription className="mt-1.5 text-sm text-muted-foreground">
                    {selectedLead.phone_number} {selectedLead.email ? `• ${selectedLead.email}` : ''}
                  </DialogDescription>
                </div>
                <Select value={selectedLead.status} onValueChange={(v) => handleStatusChange(selectedLead.id, v)}>
                  <SelectTrigger className="w-[160px] h-9 text-sm font-medium bg-muted border-border focus:ring-0">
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
              <div className="p-6 space-y-8 bg-muted/30">
                <div>
                  <h4 className="text-sm font-semibold text-foreground mb-3 uppercase tracking-wide">Requirements & Notes</h4>
                  <div className="bg-card rounded-md p-4 text-sm whitespace-pre-wrap text-foreground border border-border shadow-sm min-h-[80px]">
                    {selectedLead.notes || <span className="text-muted-foreground italic">No notes available.</span>}
                  </div>
                </div>
                
                <div>
                  <h4 className="text-sm font-semibold text-foreground mb-3 uppercase tracking-wide">Site Visits</h4>
                  {leadVisits.length === 0 ? (
                    <div className="text-sm text-muted-foreground bg-card border border-border rounded-md p-4 shadow-sm">No site visits scheduled.</div>
                  ) : (
                    <div className="space-y-3">
                      {leadVisits.map((visit: any) => (
                        <div key={visit.id} className="flex items-center justify-between bg-card border border-border p-4 rounded-md shadow-sm">
                          <div>
                            <p className="font-semibold text-foreground text-sm mb-1">{new Date(visit.date).toLocaleString([], { dateStyle: 'medium', timeStyle: 'short' })}</p>
                            <p className="text-xs text-muted-foreground">Broker: {visit.broker?.name || 'Unknown'}</p>
                            {visit.property && <p className="text-xs text-muted-foreground">Property: {visit.property.name}</p>}
                          </div>
                          <Badge variant="outline" className={`font-medium ${visit.status === 'SCHEDULED' ? 'bg-blue-50 text-blue-700 border-blue-200' : visit.status === 'CANCELLED' ? 'bg-red-50 text-red-700 border-red-200' : 'bg-muted text-foreground border-border'}`}>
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
