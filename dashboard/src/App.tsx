/* 
# ╔══════════════════════════════════════════════════════════╗
# ║         ORACLE-OS — Vecêstá.co Open Intelligence        ║
# ║         Constructed and Owned by Vecêstá.co             ║
# ║         https://github.com/vecesta-co/oracle-os         ║
# ║         License: Apache 2.0                             ║
# ╚══════════════════════════════════════════════════════════╝
*/

import React from 'react';
import { BrowserRouter, Routes, Route, Link, NavLink } from 'react-router-dom';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { LayoutDashboard, Users, ShieldCheck, Database, Settings, Terminal } from 'lucide-react';

// Components
import { AgentGraph } from './components/AgentGraph';
import { LedgerViewer } from './components/LedgerViewer';
import { BenchResults } from './components/BenchResults';
import { ComplyReport } from './components/ComplyReport';

const Overview = () => (
  <div className="p-8 space-y-8">
    <div>
      <h1 className="text-3xl font-bold mb-2">System Overview</h1>
      <p className="text-gray-400 italic">"Your agents. Your hardware. Your proof."</p>
    </div>
    
    <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
      <div className="space-y-4">
        <h2 className="text-xl font-semibold">Active Agent Graph</h2>
        <AgentGraph 
          nodes={[
            { id: '1', label: 'Planner', status: 'completed' },
            { id: '2', label: 'Researcher', status: 'running' },
            { id: '3', label: 'Auditor', status: 'pending' },
          ]} 
          edges={[
            { source: '1', target: '2' },
            { source: '1', target: '3' },
          ]} 
        />
      </div>
      
      <div className="space-y-4">
        <h2 className="text-xl font-semibold">Recent Audit Trail</h2>
        <LedgerViewer 
          events={[
            { sequence_number: 101, event_id: 'evt_x92', timestamp: new Date().toISOString(), event_type: 'agent_started', is_valid: true },
            { sequence_number: 102, event_id: 'evt_y41', timestamp: new Date().toISOString(), event_type: 'tool_call', is_valid: true },
            { sequence_number: 103, event_id: 'evt_z11', timestamp: new Date().toISOString(), event_type: 'memory_store', is_valid: true },
          ]}
        />
      </div>
    </div>
  </div>
);

const AgentSessions = () => <div className="p-8"><h1>Agent Sessions</h1></div>;
const AuditLedger = () => <div className="p-8"><LedgerViewer events={[]} /></div>;
const ComplianceCenter = () => (
  <div className="p-8 max-w-4xl mx-auto">
    <ComplyReport 
      requirements={[
        { id: '1', article: 'Article 9', description: 'Risk management system established.', status: 'compliant' },
        { id: '2', article: 'Article 14', description: 'Human oversight mechanisms implemented.', status: 'pending' },
      ]} 
    />
  </div>
);
const Benchmarks = () => (
  <div className="p-8 space-y-8">
    <BenchResults 
      data={[
        { category: 'STEM', accuracy: 0.82 },
        { category: 'Humanities', accuracy: 0.75 },
        { category: 'Reasoning', accuracy: 0.68 },
        { category: 'Coding', accuracy: 0.91 },
      ]} 
    />
  </div>
);

const queryClient = new QueryClient();

const Layout = ({ children }: { children: React.ReactNode }) => (
  <div className="flex h-screen bg-[#0A0A0A] text-[#F5F5F5]">
    {/* Sidebar */}
    <nav className="w-64 border-r border-[#1F1F1F] flex flex-col p-4">
      <div className="mb-8 px-2">
        <h1 className="text-xl font-bold text-[#6C63FF]">ORACLE-OS</h1>
        <p className="text-[10px] text-gray-500 uppercase tracking-widest">by Vecêstá.co</p>
      </div>
      
      <div className="flex-1 space-y-1">
        <NavItem to="/" icon={<LayoutDashboard size={20}/>} label="Overview" />
        <NavItem to="/agents" icon={<Users size={20}/>} label="Agents" />
        <NavItem to="/ledger" icon={<Database size={20}/>} label="Ledger" />
        <NavItem to="/comply" icon={<ShieldCheck size={20}/>} label="Compliance" />
        <NavItem to="/bench" icon={<Terminal size={20}/>} label="Benchmarks" />
      </div>

      <div className="mt-auto pt-4 border-t border-[#1F1F1F]">
        <NavItem to="/settings" icon={<Settings size={20}/>} label="Settings" />
      </div>
    </nav>

    {/* Main Content */}
    <main className="flex-1 overflow-auto bg-gradient-to-br from-[#0A0A0A] to-[#121212]">
      {children}
      
      {/* Global Footer */}
      <footer className="p-4 text-center text-xs text-gray-600 border-t border-[#1F1F1F]">
        Constructed and Owned by <span className="text-gray-400 font-semibold">Vecêstá.co</span> | v0.1.0
      </footer>
    </main>
  </div>
);

const NavItem = ({ to, icon, label }: { to: string, icon: React.ReactNode, label: string }) => (
  <NavLink 
    to={to} 
    className={({ isActive }) => `
      flex items-center gap-3 px-3 py-2 rounded-lg transition-all
      ${isActive ? 'bg-[#6C63FF]/10 text-[#6C63FF]' : 'text-gray-400 hover:text-white hover:bg-[#1F1F1F]'}
    `}
  >
    {icon}
    <span className="font-medium">{label}</span>
  </NavLink>
);

function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <BrowserRouter>
        <Layout>
          <Routes>
            <Route path="/" element={<Overview />} />
            <Route path="/agents" element={<AgentSessions />} />
            <Route path="/ledger" element={<AuditLedger />} />
            <Route path="/comply" element={<ComplianceCenter />} />
            <Route path="/bench" element={<Benchmarks />} />
          </Routes>
        </Layout>
      </BrowserRouter>
    </QueryClientProvider>
  );
}

export default App;
