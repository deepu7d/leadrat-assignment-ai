import { useEffect, useState } from 'react';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '@/components/ui/card';
import { CRM_URL } from '@/lib/constants';
import { Loader2, Users, PhoneCall, Home, XCircle, UserMinus, ArrowRight, Percent } from 'lucide-react';

type FunnelCounts = {
    NEW: number;
    CONTACTED: number;
    SITE_VISIT_DONE: number;
    SITE_VISIT_CANCELLED: number;
    DROPPED: number;
};

export function DashboardTab() {
    const [counts, setCounts] = useState<FunnelCounts | null>(null);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState<string | null>(null);

    useEffect(() => {
        let isMounted = true;

        async function fetchCounts() {
            setLoading(true);
            setError(null);
            try {
                const statuses = ["NEW", "CONTACTED", "SITE_VISIT_DONE", "SITE_VISIT_CANCELLED", "DROPPED"];
                const results = await Promise.all(
                    statuses.map(async (status) => {
                        const res = await fetch(`${CRM_URL}/leads?status=${status}&page_size=1`);
                        if (!res.ok) throw new Error(`Failed to fetch ${status}`);
                        const data = await res.json();
                        return { status, count: data.total };
                    })
                );

                if (isMounted) {
                    const newCounts = results.reduce((acc, curr) => {
                        acc[curr.status as keyof FunnelCounts] = curr.count;
                        return acc;
                    }, {} as FunnelCounts);
                    setCounts(newCounts);
                }
            } catch (err: any) {
                if (isMounted) setError(err.message || "Failed to load dashboard data.");
            } finally {
                if (isMounted) setLoading(false);
            }
        }

        fetchCounts();

        return () => { isMounted = false; };
    }, []);

    if (loading) {
        return (
            <div className="flex h-64 items-center justify-center">
                <Loader2 className="h-8 w-8 animate-spin text-slate-400" />
            </div>
        );
    }

    if (error || !counts) {
        return (
            <div className="flex h-64 items-center justify-center">
                <div className="text-red-500 font-medium bg-red-50 px-4 py-3 rounded-lg border border-red-100">{error}</div>
            </div>
        );
    }

    // Mathematical calculations
    const totalLeads = Object.values(counts).reduce((a, b) => a + b, 0);
    
    // Funnel assumes: All leads passed through NEW. 
    // Contacted includes currently CONTACTED + those who moved past it (SITE_VISIT_DONE).
    // Actually, simple count per stage is a snapshot, not historical flow.
    // Let's assume sequential: "New leads" in pipeline vs "Contacted" vs "Visited"
    // Since leads ONLY move forward (NEW -> CONTACTED -> SITE_VISIT_DONE),
    // The total people who *ever reached* CONTACTED = current CONTACTED + current SITE_VISIT_DONE
    const everContacted = counts.CONTACTED + counts.SITE_VISIT_DONE + counts.SITE_VISIT_CANCELLED;
    const everVisited = counts.SITE_VISIT_DONE; // Cancellations didn't finish the visit
    const everNew = totalLeads; // Everyone was NEW once

    const contactRate = everNew > 0 ? Math.round((everContacted / everNew) * 100) : 0;
    const visitRate = everContacted > 0 ? Math.round((everVisited / everContacted) * 100) : 0;
    const overallConversion = everNew > 0 ? Math.round((everVisited / everNew) * 100) : 0;

    return (
        <div className="space-y-8 animate-in fade-in duration-500">
            {/* Header / Summary */}
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                <Card className="bg-white border border-slate-200 shadow-sm">
                    <CardHeader className="pb-2">
                        <CardDescription className="text-slate-500 font-medium">Total Leads Generated</CardDescription>
                        <CardTitle className="text-4xl text-slate-900">{totalLeads}</CardTitle>
                    </CardHeader>
                    <CardContent>
                        <div className="flex items-center text-slate-500 text-sm font-medium">
                            <Users className="w-4 h-4 mr-1.5 opacity-75" />
                            All time volume
                        </div>
                    </CardContent>
                </Card>

                <Card className="bg-white border border-slate-200 shadow-sm">
                    <CardHeader className="pb-2">
                        <CardDescription className="text-slate-500 font-medium">Successful Site Visits</CardDescription>
                        <CardTitle className="text-4xl text-slate-900">{everVisited}</CardTitle>
                    </CardHeader>
                    <CardContent>
                        <div className="flex items-center text-slate-500 text-sm font-medium">
                            <Home className="w-4 h-4 mr-1.5 opacity-75" />
                            Conversion goal
                        </div>
                    </CardContent>
                </Card>

                <Card className="bg-white border border-slate-200 shadow-sm">
                    <CardHeader className="pb-2">
                        <CardDescription className="text-slate-500 font-medium">Overall Conversion</CardDescription>
                        <CardTitle className="text-4xl text-slate-900">{overallConversion}%</CardTitle>
                    </CardHeader>
                    <CardContent>
                        <div className="flex items-center text-slate-500 text-sm font-medium">
                            <Percent className="w-4 h-4 mr-1.5 opacity-75" />
                            New to Visited
                        </div>
                    </CardContent>
                </Card>
            </div>

            {/* Pipeline Funnel */}
            <div>
                <h3 className="text-lg font-bold text-slate-800 mb-4 tracking-tight">Active Pipeline Snapshot</h3>
                <div className="flex flex-col md:flex-row gap-4 items-stretch md:items-center">
                    {/* Step 1 */}
                    <Card className="flex-1 shadow-sm border-slate-200">
                        <CardContent className="p-6 flex flex-col items-center text-center">
                            <div className="w-12 h-12 bg-indigo-100 text-indigo-600 rounded-full flex items-center justify-center mb-4">
                                <Users className="w-6 h-6" />
                            </div>
                            <h4 className="text-sm font-bold text-slate-500 uppercase tracking-wider mb-1">New</h4>
                            <span className="text-3xl font-extrabold text-slate-900">{counts.NEW}</span>
                        </CardContent>
                    </Card>

                    <div className="hidden md:flex flex-col items-center px-2">
                        <span className="text-xs font-bold text-slate-400 mb-1">{contactRate}%</span>
                        <ArrowRight className="text-slate-300 w-6 h-6" />
                    </div>

                    {/* Step 2 */}
                    <Card className="flex-1 shadow-sm border-slate-200">
                        <CardContent className="p-6 flex flex-col items-center text-center">
                            <div className="w-12 h-12 bg-blue-100 text-blue-600 rounded-full flex items-center justify-center mb-4">
                                <PhoneCall className="w-6 h-6" />
                            </div>
                            <h4 className="text-sm font-bold text-slate-500 uppercase tracking-wider mb-1">Contacted</h4>
                            <span className="text-3xl font-extrabold text-slate-900">{counts.CONTACTED}</span>
                        </CardContent>
                    </Card>

                    <div className="hidden md:flex flex-col items-center px-2">
                        <span className="text-xs font-bold text-slate-400 mb-1">{visitRate}%</span>
                        <ArrowRight className="text-slate-300 w-6 h-6" />
                    </div>

                    {/* Step 3 */}
                    <Card className="flex-1 shadow-sm border-slate-200">
                        <CardContent className="p-6 flex flex-col items-center text-center">
                            <div className="w-12 h-12 bg-emerald-100 text-emerald-600 rounded-full flex items-center justify-center mb-4">
                                <Home className="w-6 h-6" />
                            </div>
                            <h4 className="text-sm font-bold text-slate-500 uppercase tracking-wider mb-1">Visited</h4>
                            <span className="text-3xl font-extrabold text-slate-900">{counts.SITE_VISIT_DONE}</span>
                        </CardContent>
                    </Card>
                </div>
            </div>

            {/* Drop-offs */}
            <div>
                <h3 className="text-lg font-bold text-slate-800 mb-4 tracking-tight">Drop-offs & Cancellations</h3>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                    <Card className="shadow-sm border-slate-200 bg-white">
                        <CardContent className="p-6 flex items-center gap-4">
                            <div className="w-12 h-12 bg-orange-100 text-orange-600 rounded-full flex items-center justify-center shrink-0">
                                <XCircle className="w-6 h-6" />
                            </div>
                            <div>
                                <h4 className="text-sm font-bold text-slate-500 uppercase tracking-wider mb-1">Visit Cancelled</h4>
                                <div className="text-3xl font-extrabold text-slate-900">{counts.SITE_VISIT_CANCELLED}</div>
                            </div>
                        </CardContent>
                    </Card>

                    <Card className="shadow-sm border-slate-200 bg-white">
                        <CardContent className="p-6 flex items-center gap-4">
                            <div className="w-12 h-12 bg-red-100 text-red-600 rounded-full flex items-center justify-center shrink-0">
                                <UserMinus className="w-6 h-6" />
                            </div>
                            <div>
                                <h4 className="text-sm font-bold text-slate-500 uppercase tracking-wider mb-1">Dropped Leads</h4>
                                <div className="text-3xl font-extrabold text-slate-900">{counts.DROPPED}</div>
                            </div>
                        </CardContent>
                    </Card>
                </div>
            </div>
        </div>
    );
}
