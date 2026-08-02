import { useState } from "react";
import { DashboardTab } from "@/features/dashboard/DashboardTab";
import { LeadsTab } from "@/features/leads/LeadsTab";
import { PropertiesTab } from "@/features/properties/PropertiesTab";
import { SiteVisitsTab } from "@/features/visits/SiteVisitsTab";
import {
  SidebarInset,
  SidebarProvider,
  SidebarTrigger,
} from "@/components/ui/sidebar";
import { AppSidebar } from "@/components/app-sidebar";
import { TooltipProvider } from "@/components/ui/tooltip";

export default function App() {
  const [activeTab, setActiveTab] = useState("dashboard");

  return (
    <TooltipProvider>
      <SidebarProvider>
        <AppSidebar activeTab={activeTab} setActiveTab={setActiveTab} />
        <SidebarInset>
          <header className="flex h-14 items-center gap-2 border-b border-border px-6">
            <SidebarTrigger />
          </header>

          <div className="p-6">
            <div
              className={`animate-in fade-in duration-300 mt-0 ${activeTab !== "dashboard" ? "hidden" : ""}`}
            >
              {activeTab === "dashboard" && <DashboardTab />}
            </div>
            <div
              className={`animate-in fade-in duration-300 mt-0 ${activeTab !== "leads" ? "hidden" : ""}`}
            >
              {activeTab === "leads" && <LeadsTab />}
            </div>
            <div
              className={`animate-in fade-in duration-300 mt-0 ${activeTab !== "properties" ? "hidden" : ""}`}
            >
              {activeTab === "properties" && <PropertiesTab />}
            </div>
            <div
              className={`animate-in fade-in duration-300 mt-0 ${activeTab !== "visits" ? "hidden" : ""}`}
            >
              {activeTab === "visits" && <SiteVisitsTab />}
            </div>
          </div>
        </SidebarInset>
      </SidebarProvider>
    </TooltipProvider>
  );
}
