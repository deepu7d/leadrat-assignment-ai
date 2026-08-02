import { useState } from 'react'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { DashboardTab } from '@/features/dashboard/DashboardTab'
import { LeadsTab } from '@/features/leads/LeadsTab'
import { PropertiesTab } from '@/features/properties/PropertiesTab'
import { SiteVisitsTab } from '@/features/visits/SiteVisitsTab'

export default function App() {
  const [activeTab, setActiveTab] = useState('dashboard')

  return (
    <div className="min-h-screen bg-slate-50 text-slate-900 font-sans selection:bg-slate-200">
      <header className="bg-white border-b border-slate-200 sticky top-0 z-10 shadow-sm">
        <div className="max-w-6xl mx-auto px-6 h-16 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <h1 className="text-lg font-bold tracking-tight text-slate-900">Homie Admin</h1>
          </div>
        </div>
      </header>

      <main className="max-w-6xl mx-auto px-6 py-10">
        <Tabs value={activeTab} onValueChange={setActiveTab} className="w-full space-y-8">
          <TabsList className="bg-slate-100/50 border border-slate-200 p-1 rounded-lg h-auto inline-flex overflow-x-auto max-w-full">
            <TabsTrigger value="dashboard" className="px-5 py-2 text-sm font-medium rounded-md data-[state=active]:bg-white data-[state=active]:shadow-sm data-[state=active]:text-slate-900 text-slate-500 transition-all">Dashboard</TabsTrigger>
            <TabsTrigger value="leads" className="px-5 py-2 text-sm font-medium rounded-md data-[state=active]:bg-white data-[state=active]:shadow-sm data-[state=active]:text-slate-900 text-slate-500 transition-all">Leads</TabsTrigger>
            <TabsTrigger value="properties" className="px-5 py-2 text-sm font-medium rounded-md data-[state=active]:bg-white data-[state=active]:shadow-sm data-[state=active]:text-slate-900 text-slate-500 transition-all">Properties</TabsTrigger>
            <TabsTrigger value="visits" className="px-5 py-2 text-sm font-medium rounded-md data-[state=active]:bg-white data-[state=active]:shadow-sm data-[state=active]:text-slate-900 text-slate-500 transition-all">Site Visits</TabsTrigger>
          </TabsList>
          
          <TabsContent value="dashboard" className={`animate-in fade-in duration-300 mt-0 ${activeTab !== 'dashboard' ? 'hidden' : ''}`}>
            {activeTab === 'dashboard' && <DashboardTab />}
          </TabsContent>
          <TabsContent value="leads" className={`animate-in fade-in duration-300 mt-0 ${activeTab !== 'leads' ? 'hidden' : ''}`}>
            {activeTab === 'leads' && <LeadsTab />}
          </TabsContent>
          <TabsContent value="properties" className={`animate-in fade-in duration-300 mt-0 ${activeTab !== 'properties' ? 'hidden' : ''}`}>
            {activeTab === 'properties' && <PropertiesTab />}
          </TabsContent>
          <TabsContent value="visits" className={`animate-in fade-in duration-300 mt-0 ${activeTab !== 'visits' ? 'hidden' : ''}`}>
            {activeTab === 'visits' && <SiteVisitsTab />}
          </TabsContent>
        </Tabs>
      </main>
    </div>
  )
}
