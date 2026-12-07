import React from 'react';
import {
  LayoutDashboard,
  AlertOctagon,
  SearchCheck,
  Activity,
  Bell,
  UploadCloud,
  FileText,
  Server
} from 'lucide-react';

export type NavTab = 
  | 'overview' 
  | 'incidents' 
  | 'detail' 
  | 'metrics_logs' 
  | 'alerts' 
  | 'datasets' 
  | 'reports';

interface SidebarProps {
  currentTab: NavTab;
  onSelectTab: (tab: NavTab) => void;
  activeAlertCount: number;
}

export const Sidebar: React.FC<SidebarProps> = ({ currentTab, onSelectTab, activeAlertCount }) => {
  const navItems = [
    { id: 'overview', label: 'Overview Dashboard', icon: LayoutDashboard },
    { id: 'incidents', label: 'Incident Explorer', icon: AlertOctagon },
    { id: 'detail', label: 'Root-Cause Diagnosis', icon: SearchCheck },
    { id: 'metrics_logs', label: 'Metrics & Apache Logs', icon: Activity },
    { id: 'alerts', label: 'Alert Center', icon: Bell, badge: activeAlertCount > 0 ? activeAlertCount : undefined },
    { id: 'datasets', label: 'Dataset & Ingestion', icon: UploadCloud },
    { id: 'reports', label: 'AI Incident Reports', icon: FileText },
  ];

  return (
    <aside className="w-60 bg-[#0f172a] border-r border-slate-800 flex flex-col justify-between shrink-0 select-none h-[calc(100vh-53px)] sticky top-[53px] z-30 overflow-y-auto">
      <div className="p-3.5 space-y-1">
        <div className="text-[10px] font-semibold tracking-wider text-slate-500 uppercase px-3 py-2">
          Operations Console
        </div>
        {navItems.map((item) => {
          const Icon = item.icon;
          const isActive = currentTab === item.id;
          return (
            <button
              key={item.id}
              onClick={() => onSelectTab(item.id as NavTab)}
              className={`w-full flex items-center justify-between px-3 py-2.5 rounded-lg text-xs font-medium transition-all cursor-pointer ${
                isActive
                  ? 'bg-cyan-500/10 text-cyan-400 border border-cyan-500/20 shadow-sm font-semibold'
                  : 'text-slate-400 hover:text-slate-200 hover:bg-slate-800/60'
              }`}
            >
              <div className="flex items-center space-x-2.5">
                <Icon className={`w-4 h-4 shrink-0 ${isActive ? 'text-cyan-400' : 'text-slate-400'}`} />
                <span className="truncate">{item.label}</span>
              </div>
              {item.badge !== undefined && (
                <span className="bg-rose-500 text-white text-[10px] font-bold px-1.5 py-0.2 rounded-full">
                  {item.badge}
                </span>
              )}
            </button>
          );
        })}
      </div>

      {/* Bottom Node Spec Footer */}
      <div className="p-3.5 border-t border-slate-800/80 m-2 rounded-xl bg-slate-900/60">
        <div className="flex items-center space-x-2 text-[11px] text-slate-300 font-semibold mb-1">
          <Server className="w-3.5 h-3.5 text-cyan-400 shrink-0" />
          <span className="truncate">Active Portal Cluster</span>
        </div>
        <div className="text-[10px] text-slate-500 font-mono space-y-0.5">
          <div>Nodes: 4 Active Workers</div>
          <div>Inference: Dual Model (RF + IF)</div>
        </div>
      </div>
    </aside>
  );
};
