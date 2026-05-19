/* 
# ╔══════════════════════════════════════════════════════════╗
# ║         ORACLE-OS — Vecêstá.co Open Intelligence        ║
# ║         Constructed and Owned by Vecêstá.co             ║
# ║         https://github.com/vecesta-co/oracle-os         ║
# ║         License: Apache 2.0                             ║
# ╚══════════════════════════════════════════════════════════╝
*/

import React from 'react';
import { ShieldCheck, AlertCircle } from 'lucide-react';

interface LedgerEvent {
  sequence_number: number;
  event_id: string;
  timestamp: string;
  event_type: string;
  is_valid: boolean;
}

export const LedgerViewer: React.FC<{ events: LedgerEvent[] }> = ({ events }) => {
  return (
    <div className="oracle-glass rounded-xl overflow-hidden">
      <table className="w-full text-left border-collapse">
        <thead>
          <tr className="bg-[#1F1F1F] text-gray-400 text-xs uppercase tracking-widest">
            <th className="p-4">Seq</th>
            <th className="p-4">Event ID</th>
            <th className="p-4">Type</th>
            <th className="p-4">Timestamp</th>
            <th className="p-4">Integrity</th>
          </tr>
        </thead>
        <tbody className="text-sm">
          {events.map((event) => (
            <tr key={event.event_id} className="border-t border-[#1F1F1F] hover:bg-[#121212] transition-colors">
              <td className="p-4 font-mono text-gray-500">{event.sequence_number}</td>
              <td className="p-4 font-mono text-gray-300">{event.event_id.slice(0, 8)}...</td>
              <td className="p-4">
                <span className="bg-[#6C63FF]/10 text-[#6C63FF] px-2 py-0.5 rounded text-xs">
                  {event.event_type}
                </span>
              </td>
              <td className="p-4 text-gray-400">{new Date(event.timestamp).toLocaleString()}</td>
              <td className="p-4">
                {event.is_valid ? (
                  <div className="flex items-center gap-1 text-green-500">
                    <ShieldCheck size={14} />
                    <span>Signed</span>
                  </div>
                ) : (
                  <div className="flex items-center gap-1 text-red-500">
                    <AlertCircle size={14} />
                    <span>Tampered</span>
                  </div>
                )}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
};
