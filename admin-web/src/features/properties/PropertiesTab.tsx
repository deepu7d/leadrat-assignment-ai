import { useState, useEffect } from 'react'
import { Card, CardContent } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { CRM_URL } from '@/lib/constants'
import { LoadingState } from '@/components/shared/LoadingState'
import { EmptyState } from '@/components/shared/EmptyState'
import { Pagination } from '@/components/shared/Pagination'

export function PropertiesTab() {
  const [data, setData] = useState<{ items: any[], total: number, pages: number, page: number } | null>(null)
  const [loading, setLoading] = useState(true)
  const [page, setPage] = useState(1)
  
  const fetchProperties = async (p: number) => {
    setLoading(true)
    try {
      const res = await fetch(`${CRM_URL}/properties?page=${p}&page_size=12&sort_by=name&sort_order=asc`)
      if (res.ok) setData(await res.json())
    } catch (e) {
      console.error(e)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { fetchProperties(page) }, [page])

  if (loading && !data) return <LoadingState />

  return (
    <div className="space-y-6">
      {!data?.items.length ? (
        <EmptyState message="No properties found." />
      ) : (
        <>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6">
            {data.items.map(prop => (
              <Card key={prop.id} className="overflow-hidden shadow-sm hover:shadow-md transition-all border-slate-200 flex flex-col rounded-xl bg-white">
                <div className="h-32 bg-slate-100 flex items-center justify-center relative overflow-hidden border-b border-slate-100">
                  <span className="text-slate-400 font-medium text-sm tracking-widest uppercase">{prop.type}</span>
                  <Badge className="absolute top-3 right-3 shadow-sm font-medium bg-white/90 text-slate-700 border-slate-200 backdrop-blur-sm" variant="outline">
                    {prop.construction_status === 'completed' ? 'Ready' : 'Under Const.'}
                  </Badge>
                </div>
                <CardContent className="p-5 flex-1 flex flex-col">
                  <h3 className="font-semibold text-lg mb-1 text-slate-900 line-clamp-1">{prop.name}</h3>
                  <div className="text-slate-500 text-sm mb-5">
                    {prop.location}
                  </div>
                  <div className="mt-auto space-y-3">
                    <div className="flex justify-between items-center text-sm">
                      <span className="text-slate-500">Area</span>
                      <span className="font-medium text-slate-700">{(prop.saleable_area_sqft).toLocaleString()} sqft</span>
                    </div>
                    <div className="flex justify-between items-center pt-3 border-t border-slate-100">
                      <span className="text-xs font-semibold text-slate-400 uppercase tracking-wide">Price</span>
                      <span className="font-semibold text-slate-900">₹{(prop.price / 100000).toFixed(2)} L</span>
                    </div>
                  </div>
                </CardContent>
              </Card>
            ))}
          </div>
          <Card className="shadow-sm border-slate-200 rounded-xl overflow-hidden bg-white">
            <Pagination page={data.page} pages={data.pages} onPageChange={setPage} />
          </Card>
        </>
      )}
    </div>
  )
}
