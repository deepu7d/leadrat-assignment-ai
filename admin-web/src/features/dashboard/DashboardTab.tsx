import { useEffect, useState } from "react";
import {
  Card,
  CardContent,
  CardHeader,
  CardTitle,
  CardDescription,
} from "@/components/ui/card";
import { CRM_URL } from "@/lib/constants";
import {
  Loader2,
  Users,
  PhoneCall,
  Home,
  XCircle,
  UserMinus,
  ArrowRight,
  Percent,
} from "lucide-react";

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
        const statuses = [
          "NEW",
          "CONTACTED",
          "SITE_VISIT_DONE",
          "SITE_VISIT_CANCELLED",
          "DROPPED",
        ];
        const results = await Promise.all(
          statuses.map(async (status) => {
            const res = await fetch(
              `${CRM_URL}/leads?status=${status}&page_size=1`,
            );
            if (!res.ok) throw new Error(`Failed to fetch ${status}`);
            const data = await res.json();
            return { status, count: data.total };
          }),
        );

        if (isMounted) {
          const newCounts = results.reduce((acc, curr) => {
            acc[curr.status as keyof FunnelCounts] = curr.count;
            return acc;
          }, {} as FunnelCounts);
          setCounts(newCounts);
        }
      } catch (err: any) {
        if (isMounted)
          setError(err.message || "Failed to load dashboard data.");
      } finally {
        if (isMounted) setLoading(false);
      }
    }

    fetchCounts();

    return () => {
      isMounted = false;
    };
  }, []);

  if (loading) {
    return (
      <div className="flex h-64 items-center justify-center">
        <Loader2 className="h-8 w-8 animate-spin text-muted-foreground" />
      </div>
    );
  }

  if (error || !counts) {
    return (
      <div className="flex h-64 items-center justify-center">
        <div className="text-destructive font-medium bg-destructive/10 px-4 py-3 rounded-lg border border-destructive/20">
          {error}
        </div>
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
  const everContacted =
    counts.CONTACTED + counts.SITE_VISIT_DONE + counts.SITE_VISIT_CANCELLED;
  const everVisited = counts.SITE_VISIT_DONE; // Cancellations didn't finish the visit
  const everNew = totalLeads; // Everyone was NEW once

  const contactRate =
    everNew > 0 ? Math.round((everContacted / everNew) * 100) : 0;
  const visitRate =
    everContacted > 0 ? Math.round((everVisited / everContacted) * 100) : 0;
  const overallConversion =
    everNew > 0 ? Math.round((everVisited / everNew) * 100) : 0;

  return (
    <div className="space-y-8 animate-in fade-in duration-500">
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-8">
        {/* Left Side: Pipeline Funnel */}
        <div className="lg:col-span-7 xl:col-span-8 flex flex-col">
          <h3 className="text-lg font-bold text-foreground mb-4 tracking-tight">
            Active Pipeline Snapshot
          </h3>
          <div className="flex-1 flex justify-center items-center bg-card rounded-xl border border-border shadow-sm p-8 min-h-[400px]">
            <svg
              viewBox="0 0 400 320"
              className="w-full h-full max-h-[450px] font-sans overflow-visible"
            >
              {/* Level 1: New */}
              <path
                d="M 20 20 L 380 20 L 337.5 105 L 62.5 105 Z"
                fill="#145388"
              />
              <path
                d="M 20 20 L 200 20 L 200 105 L 62.5 105 Z"
                fill="rgba(0,0,0,0.15)"
              />
              <ellipse cx="200" cy="20" rx="180" ry="6" fill="#104772" />
              <text
                x="200"
                y="55"
                textAnchor="middle"
                fill="#e0f2fe"
                fontSize="16"
                fontWeight="500"
                letterSpacing="0.05em"
              >
                New
              </text>
              <text
                x="200"
                y="90"
                textAnchor="middle"
                fill="#ffffff"
                fontSize="32"
                fontWeight="bold"
              >
                {counts.NEW}
              </text>

              {/* Level 2: Contacted */}
              <path
                d="M 65 110 L 335 110 L 292.5 195 L 107.5 195 Z"
                fill="#3098d3"
              />
              <path
                d="M 65 110 L 200 110 L 200 195 L 107.5 195 Z"
                fill="rgba(0,0,0,0.15)"
              />
              <text
                x="200"
                y="145"
                textAnchor="middle"
                fill="#f0f9ff"
                fontSize="16"
                fontWeight="500"
                letterSpacing="0.05em"
              >
                Contacted
              </text>
              <text
                x="200"
                y="180"
                textAnchor="middle"
                fill="#ffffff"
                fontSize="32"
                fontWeight="bold"
              >
                {counts.CONTACTED}
              </text>

              {/* Level 3: Visited */}
              <path
                d="M 110 200 L 290 200 L 247.5 285 L 152.5 285 Z"
                fill="#f59823"
              />
              <path
                d="M 110 200 L 200 200 L 200 285 L 152.5 285 Z"
                fill="rgba(0,0,0,0.15)"
              />
              <text
                x="200"
                y="235"
                textAnchor="middle"
                fill="#fffbeb"
                fontSize="16"
                fontWeight="500"
                letterSpacing="0.05em"
              >
                Visited
              </text>
              <text
                x="200"
                y="270"
                textAnchor="middle"
                fill="#ffffff"
                fontSize="32"
                fontWeight="bold"
              >
                {counts.SITE_VISIT_DONE}
              </text>

              {/* Conversion Lines */}
              <path
                d="M 338 107.5 L 365 107.5"
                stroke="#94a3b8"
                strokeWidth="1.5"
                strokeDasharray="2,2"
              />
              <text
                x="370"
                y="112"
                fill="#64748b"
                fontSize="13"
                fontWeight="600"
              >
                {contactRate}%
              </text>

              <path
                d="M 293 197.5 L 335 197.5"
                stroke="#94a3b8"
                strokeWidth="1.5"
                strokeDasharray="2,2"
              />
              <text
                x="340"
                y="202"
                fill="#64748b"
                fontSize="13"
                fontWeight="600"
              >
                {visitRate}%
              </text>

              {/* Bottom stand */}
              <rect
                x="140"
                y="295"
                width="120"
                height="6"
                rx="3"
                fill="#f7c244"
              />
            </svg>
          </div>
        </div>

        {/* Right Side: Summary Cards */}
        <div className="lg:col-span-5 xl:col-span-4 flex flex-col space-y-4">
          <h3 className="text-lg font-bold text-foreground mb-4 tracking-tight">
            Key Metrics
          </h3>

          <Card className="bg-card border border-border shadow-sm flex-1 flex flex-col justify-center">
            <CardHeader className="pb-2">
              <CardDescription className="text-muted-foreground font-medium">
                Total Leads Generated
              </CardDescription>
              <CardTitle className="text-4xl text-foreground">
                {totalLeads}
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="flex items-center text-muted-foreground text-sm font-medium">
                <Users className="w-4 h-4 mr-1.5 opacity-75" />
                All time volume
              </div>
            </CardContent>
          </Card>

          <Card className="bg-card border border-border shadow-sm flex-1 flex flex-col justify-center">
            <CardHeader className="pb-2">
              <CardDescription className="text-muted-foreground font-medium">
                Successful Site Visits
              </CardDescription>
              <CardTitle className="text-4xl text-foreground">
                {everVisited}
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="flex items-center text-muted-foreground text-sm font-medium">
                <Home className="w-4 h-4 mr-1.5 opacity-75" />
                Conversion goal
              </div>
            </CardContent>
          </Card>

          <Card className="bg-card border border-border shadow-sm flex-1 flex flex-col justify-center">
            <CardHeader className="pb-2">
              <CardDescription className="text-muted-foreground font-medium">
                Overall Conversion
              </CardDescription>
              <CardTitle className="text-4xl text-foreground">
                {overallConversion}%
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="flex items-center text-muted-foreground text-sm font-medium">
                <Percent className="w-4 h-4 mr-1.5 opacity-75" />
                New to Visited
              </div>
            </CardContent>
          </Card>
        </div>
      </div>

      {/* Bottom: Drop-offs */}
      <div>
        <h3 className="text-lg font-bold text-foreground mb-4 tracking-tight">
          Drop-offs & Cancellations
        </h3>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <Card className="shadow-sm border-border bg-card">
            <CardContent className="p-6 flex items-center gap-4">
              <div className="w-12 h-12 bg-orange-100 text-orange-600 rounded-full flex items-center justify-center shrink-0">
                <XCircle className="w-6 h-6" />
              </div>
              <div>
                <h4 className="text-sm font-bold text-muted-foreground uppercase tracking-wider mb-1">
                  Visit Cancelled
                </h4>
                <div className="text-3xl font-medium text-foreground">
                  {counts.SITE_VISIT_CANCELLED}
                </div>
              </div>
            </CardContent>
          </Card>

          <Card className="shadow-sm border-border bg-card">
            <CardContent className="p-6 flex items-center gap-4">
              <div className="w-12 h-12 bg-red-100 text-red-600 rounded-full flex items-center justify-center shrink-0">
                <UserMinus className="w-6 h-6" />
              </div>
              <div>
                <h4 className="text-sm font-bold text-muted-foreground uppercase tracking-wider mb-1">
                  Dropped Leads
                </h4>
                <div className="text-3xl font-medium text-foreground">
                  {counts.DROPPED}
                </div>
              </div>
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  );
}
