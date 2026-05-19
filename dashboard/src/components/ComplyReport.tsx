/* 
# ╔══════════════════════════════════════════════════════════╗
# ║         ORACLE-OS — Vecêstá.co Open Intelligence        ║
# ║         Constructed and Owned by Vecêstá.co             ║
# ║         https://github.com/vecesta-co/oracle-os         ║
# ║         License: Apache 2.0                             ║
# ╚══════════════════════════════════════════════════════════╝
*/

import React from 'react';
import { FileText, Download, CheckCircle2 } from 'lucide-react';

interface Requirement {
  id: string;
  article: str;
  description: string;
  status: 'compliant' | 'pending' | 'action_required';
}

export const ComplyReport: React.FC<{ requirements: Requirement[] }> = ({ requirements }) => {
  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <div>
          <h2 className="text-2xl font-bold">EU AI Act Evidence</h2>
          <p className="text-gray-400">Risk Level: <span className="text-yellow-500 font-semibold uppercase tracking-wider">High Risk</span></p>
        </div>
        <button className="flex items-center gap-2 bg-[#6C63FF] hover:bg-[#5a52d5] text-white px-4 py-2 rounded-lg transition-colors">
          <Download size={18} />
          <span>Export Dossier</span>
        </button>
      </div>

      <div className="grid gap-4">
        {requirements.map((req) => (
          <div key={req.id} className="oracle-glass p-4 rounded-xl flex items-start gap-4">
            <div className={`mt-1 ${req.status === 'compliant' ? 'text-green-500' : 'text-yellow-500'}`}>
              <CheckCircle2 size={20} />
            </div>
            <div className="flex-1">
              <div className="flex justify-between items-center mb-1">
                <span className="text-xs font-mono text-gray-500">{req.article}</span>
                <span className={`text-[10px] uppercase font-bold px-1.5 py-0.5 rounded ${
                  req.status === 'compliant' ? 'bg-green-500/10 text-green-500' : 'bg-yellow-500/10 text-yellow-500'
                }`}>
                  {req.status.replace('_', ' ')}
                </span>
              </div>
              <p className="text-sm text-gray-300 font-medium">{req.description}</p>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};
