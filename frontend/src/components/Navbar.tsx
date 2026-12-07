import React from 'react';
import { Activity, Bell, LogOut, Sparkles } from 'lucide-react';
import { UserProfile } from '../services/api';

interface NavbarProps {
  activeAlerts: number;
  isBackendConnected: boolean;
  currentUser: UserProfile | null;
  onLogout: () => void;
  onNavigateToAlerts?: () => void;
  onOpenSimulator?: () => void;
}

export const Navbar: React.FC<NavbarProps> = ({
  activeAlerts,
  isBackendConnected,
  currentUser,
  onLogout,
  onNavigateToAlerts,
  onOpenSimulator,
}) => {
  const userInitials = currentUser?.full_name
    ? currentUser.full_name
        .split(' ')
        .map((n) => n[0])
        .join('')
        .slice(0, 2)
        .toUpperCase()
    : 'OP';

  return (
    <header className="sticky top-0 z-40 bg-[#0f172a]/95 backdrop-blur border-b border-slate-800 px-6 py-2.5 flex items-center justify-between">
      {/* Brand & Title */}
      <div className="flex items-center space-x-3">
        <div className="w-8 h-8 rounded-lg bg-gradient-to-tr from-cyan-600 to-blue-600 flex items-center justify-center shadow-md shadow-cyan-500/20 shrink-0">
          <Activity className="w-4 h-4 text-white" />
        </div>
        <div>
          <h1 className="text-sm font-bold tracking-tight text-white leading-tight">
            MindX Incident Ops
          </h1>
          <p className="text-[11px] text-slate-400 font-normal">
            AI-Powered Exam Portal Slowdown Root-Cause Analysis
          </p>
        </div>
      </div>

      {/* Right Controls: Simulator, Backend Dot, Notification Bell, User Profile & Logout */}
      <div className="flex items-center space-x-3">
        {onOpenSimulator && (
          <button
            type="button"
            onClick={onOpenSimulator}
            className="flex items-center space-x-1.5 px-3 py-1.5 rounded-lg bg-cyan-600/15 hover:bg-cyan-600/25 border border-cyan-500/30 text-cyan-300 text-xs font-semibold transition-colors cursor-pointer"
          >
            <Sparkles className="w-3.5 h-3.5 text-cyan-400" />
            <span className="hidden sm:inline">Simulate Telemetry</span>
          </button>
        )}

        {/* Compact Backend Connection Indicator */}
        <div
          className="flex items-center space-x-1.5 px-2.5 py-1 rounded-md bg-slate-900/80 border border-slate-800 text-[11px]"
          title={
            isBackendConnected
              ? 'FastAPI Backend Connected: Healthy'
              : 'FastAPI Backend Disconnected: Check http://127.0.0.1:8000'
          }
          aria-label={isBackendConnected ? 'Backend Connected' : 'Backend Disconnected'}
        >
          <span
            className={`w-2 h-2 rounded-full ${
              isBackendConnected ? 'bg-emerald-400 animate-pulse' : 'bg-rose-500'
            }`}
          />
          <span className="text-slate-400 hidden sm:inline">
            {isBackendConnected ? 'API Connected' : 'API Offline'}
          </span>
        </div>

        {/* Notification Bell */}
        <button
          onClick={onNavigateToAlerts}
          title={
            activeAlerts > 0
              ? `${activeAlerts} active alert${activeAlerts === 1 ? '' : 's'} — click to open Alert Center`
              : 'Alert Center — no active alerts'
          }
          className="relative p-1.5 text-slate-400 hover:text-white hover:bg-slate-800/80 rounded-lg transition-colors cursor-pointer"
          aria-label="Open Alert Center"
        >
          <Bell className="w-4 h-4" />
          {activeAlerts > 0 && (
            <span className="absolute -top-1 -right-1 bg-rose-500 text-white text-[9px] font-bold px-1.5 py-0.2 rounded-full leading-tight shadow-sm">
              {activeAlerts}
            </span>
          )}
        </button>

        {/* User Profile & Logout */}
        <div className="flex items-center space-x-3 pl-3 border-l border-slate-800">
          <div className="flex items-center space-x-2">
            <div className="w-7 h-7 rounded-full bg-cyan-500/10 border border-cyan-500/30 flex items-center justify-center text-[11px] font-bold text-cyan-400">
              {userInitials}
            </div>
            <div className="hidden lg:block text-left text-xs">
              <div className="font-semibold text-slate-200 leading-tight">
                {currentUser?.full_name || 'Operations Lead'}
              </div>
              <div className="text-[10px] text-slate-400 font-mono">
                {currentUser?.role || 'Lead DevOps SRE'}
              </div>
            </div>
          </div>

          <button
            onClick={onLogout}
            title="Sign out of Operations Console"
            className="p-1.5 text-slate-400 hover:text-rose-400 hover:bg-slate-800/80 rounded-lg transition-colors cursor-pointer"
            aria-label="Sign out"
          >
            <LogOut className="w-4 h-4" />
          </button>
        </div>
      </div>
    </header>
  );
};
