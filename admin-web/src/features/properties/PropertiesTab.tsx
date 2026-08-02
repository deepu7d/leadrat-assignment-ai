import { useState, useEffect } from 'react'
import { Card, CardContent } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Input } from '@/components/ui/input'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'
import { Button } from '@/components/ui/button'
import { CRM_URL } from '@/lib/constants'
import { LoadingState } from '@/components/shared/LoadingState'
import { EmptyState } from '@/components/shared/EmptyState'
import { Pagination } from '@/components/shared/Pagination'
import { Search } from 'lucide-react'

export function PropertiesTab() {
  const [data, setData] = useState<{ items: any[], total: number, pages: number, page: number } | null>(null)
  const [loading, setLoading] = useState(true)
  const [page, setPage] = useState(1)
  const [pageSize, setPageSize] = useState(12)
  
  // Filter states
  const [searchInput, setSearchInput] = useState('')
  const [bhkInput, setBhkInput] = useState('ALL')
  const [minPriceInput, setMinPriceInput] = useState('')
  const [maxPriceInput, setMaxPriceInput] = useState('')
  
  const [activeFilters, setActiveFilters] = useState({ q: '', type: 'ALL', price_min: '', price_max: '' })

  const fetchProperties = async (p: number, ps: number, filters: typeof activeFilters) => {
    setLoading(true)
    try {
      let url = `${CRM_URL}/properties?page=${p}&page_size=${ps}&sort_by=name&sort_order=asc`
      if (filters.q) url += `&q=${encodeURIComponent(filters.q)}`
      if (filters.type && filters.type !== 'ALL') url += `&type=${filters.type}`
      if (filters.price_min) url += `&price_min=${filters.price_min}`
      if (filters.price_max) url += `&price_max=${filters.price_max}`
      
      const res = await fetch(url)
      if (res.ok) setData(await res.json())
    } catch (e) {
      console.error(e)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { 
    fetchProperties(page, pageSize, activeFilters) 
  }, [page, pageSize, activeFilters])

  const applyFilters = () => {
    setPage(1)
    setActiveFilters({ 
      q: searchInput, 
      type: bhkInput,
      price_min: minPriceInput,
      price_max: maxPriceInput
    })
  }

  return (
    <div className="space-y-6">
      {/* Filters Bar */}
      <Card className="shadow-sm border-border bg-card rounded-xl">
        <CardContent className="p-4 flex flex-col md:flex-row gap-4 items-center">
          <Input 
            placeholder="Search by name, location..." 
            value={searchInput}
            onChange={(e) => setSearchInput(e.target.value)}
            className="w-full md:flex-1 h-9 bg-muted border-border text-sm"
            onKeyDown={(e) => e.key === 'Enter' && applyFilters()}
          />
          <div className="flex flex-wrap md:flex-nowrap w-full md:w-auto items-center gap-3">
            <Select value={bhkInput} onValueChange={(v) => setBhkInput(v || '')}>
              <SelectTrigger className="w-full md:w-[130px] h-9 bg-muted border-border text-sm">
                <SelectValue placeholder="Type" />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="ALL">All Types</SelectItem>
                <SelectItem value="1BHK">1 BHK</SelectItem>
                <SelectItem value="2BHK">2 BHK</SelectItem>
                <SelectItem value="3BHK">3 BHK</SelectItem>
                <SelectItem value="4BHK">4 BHK</SelectItem>
                <SelectItem value="VILLA">Villa</SelectItem>
              </SelectContent>
            </Select>
            <div className="flex items-center gap-2 w-full md:w-auto">
              <Input 
                type="number"
                placeholder="Min ₹" 
                value={minPriceInput}
                onChange={(e) => setMinPriceInput(e.target.value)}
                className="w-full md:w-[100px] h-9 bg-muted border-border text-sm"
                onKeyDown={(e) => e.key === 'Enter' && applyFilters()}
              />
              <span className="text-muted-foreground">-</span>
              <Input 
                type="number"
                placeholder="Max ₹" 
                value={maxPriceInput}
                onChange={(e) => setMaxPriceInput(e.target.value)}
                className="w-full md:w-[100px] h-9 bg-muted border-border text-sm"
                onKeyDown={(e) => e.key === 'Enter' && applyFilters()}
              />
            </div>
            <Button onClick={applyFilters} size="sm" className="w-full md:w-auto h-9 bg-primary text-primary-foreground shrink-0">
              <Search className="w-4 h-4 mr-1.5" /> Search
            </Button>
          </div>
        </CardContent>
      </Card>

      {loading && !data ? (
        <LoadingState />
      ) : !data?.items.length ? (
        <EmptyState message="No properties found matching your criteria." />
      ) : (
        <>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6">
            {data.items.map(prop => (
              <Card key={prop.id} className="overflow-hidden shadow-sm hover:shadow-md transition-all border-border flex flex-col rounded-xl bg-card">
                <div className="h-32 bg-muted flex items-center justify-center relative overflow-hidden border-b border-border">
                  <span className="text-muted-foreground font-medium text-sm tracking-widest uppercase">{prop.type}</span>
                  <Badge className="absolute top-3 right-3 shadow-sm font-medium bg-card/90 text-foreground border-border backdrop-blur-sm" variant="outline">
                    {prop.construction_status === 'completed' ? 'Ready' : 'Under Const.'}
                  </Badge>
                </div>
                <CardContent className="p-5 flex-1 flex flex-col">
                  <h3 className="font-semibold text-lg mb-1 text-foreground line-clamp-1">{prop.name}</h3>
                  <div className="text-muted-foreground text-sm mb-5">
                    {prop.location}
                  </div>
                  <div className="mt-auto space-y-3">
                    <div className="flex justify-between items-center text-sm">
                      <span className="text-muted-foreground">Area</span>
                      <span className="font-medium text-foreground">{(prop.saleable_area_sqft).toLocaleString()} sqft</span>
                    </div>
                    <div className="flex justify-between items-center pt-3 border-t border-border">
                      <span className="text-xs font-semibold text-muted-foreground uppercase tracking-wide">Price</span>
                      <span className="font-semibold text-foreground">₹{(prop.price / 100000).toFixed(2)} L</span>
                    </div>
                  </div>
                </CardContent>
              </Card>
            ))}
          </div>
          <Card className="shadow-sm border-border rounded-xl overflow-hidden bg-card">
            <Pagination page={data.page} pages={data.pages} onPageChange={setPage} pageSize={pageSize} onPageSizeChange={(newSize) => { setPageSize(newSize); setPage(1); }} pageSizeOptions={[12, 24, 48, 96]} />
          </Card>
        </>
      )}
    </div>
  )
}
