# src/components/Dashboard.tsx
import React, { useEffect, useState, useRef } from 'react';

interface TelemetryEvent {
  timestamp: string;
  type: string;
  message: string;
  tag?: string;
  prediction?: string;
  camera_id?: string;
  wear_score?: number;
}

export default function Dashboard({ athletesCount }: { athletesCount: number }) {
  const [events, setEvents] = useState<TelemetryEvent[]>([]);
  const ws = useRef<WebSocket | null>(null);
  const terminalEndRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    ws.current = new WebSocket('ws://127.0.0.1:8000/api/v1/telemetry/ws');
    ws.current.onmessage = (event) => {
      const data = JSON.parse(event.data);
      setEvents(prev => [...prev, data].slice(-50));
    };
    return () => { ws.current?.close(); };
  }, []);

  useEffect(() => {
    terminalEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [events]);

  return (
    <div>
      <h1 className="text-5xl font-semibold tracking-tighter mb-2">Edge Node Operational</h1>
      <p className="text-zinc-400 mb-8">BitNet Inference Active • Automerge P2P Ready</p>
      <div className="grid grid-cols-3 gap-4 mb-6">
        <div className="bg-zinc-900 border border-zinc-800 rounded-3xl p-8">
          <div className="text-emerald-400 text-xs font-medium tracking-widest mb-2">REVENUE (OFFLINE LEDGER)</div>
          <div className="text-6xl font-semibold tabular-nums">$2,840</div>
        </div>
        <div className="bg-zinc-900 border border-zinc-800 rounded-3xl p-8">
          <div className="text-emerald-400 text-xs font-medium tracking-widest mb-2">ACTIVE ATHLETES</div>
          <div className="text-6xl font-semibold tabular-nums">{athletesCount || 47}</div>
        </div>
        <div className="bg-zinc-900 border border-zinc-800 rounded-3xl p-8">
          <div className="text-emerald-400 text-xs font-medium tracking-widest mb-2">NODE STATUS</div>
          <div className="text-6xl font-semibold tabular-nums text-emerald-500">LIVE</div>
        </div>
      </div>
      <div className="bg-[#0a0a0a] border border-zinc-800 rounded-3xl overflow-hidden flex flex-col h-72">
        <div className="bg-zinc-900/50 border-b border-zinc-800 px-6 py-3 flex items-center justify-between">
          <div className="text-xs font-medium text-zinc-400 tracking-widest">BITNET 1.58B INFERENCE TERMINAL</div>
          <div className="flex gap-2 items-center">
            <span className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse"></span>
            <span className="text-[10px] text-emerald-500 font-mono">WS_CONNECTED</span>
          </div>
        </div>
        <div className="p-6 font-mono text-xs overflow-y-auto flex-1 space-y-2">
          {events.map((e, i) => (
            <div key={i} className="flex gap-4">
              <span className="text-zinc-500 shrink-0">[{new Date(e.timestamp).toLocaleTimeString()}]</span>
              <span className={`${e.type === 'rfid' ? 'text-blue-400' : e.type === 'camera' ? 'text-amber-400' : 'text-emerald-400'} shrink-0 w-16`}>
                {e.type.toUpperCase()}
              </span>
              <span className={`${e.message.includes('FLAG') ? 'text-red-400 bg-red-400/10 px-1 rounded' : 'text-zinc-300'}`}>
                {e.tag ? `[${e.tag}] ` : e.camera_id ? `[${e.camera_id}] ` : ''}{e.message}
              </span>
            </div>
          ))}
          <div ref={terminalEndRef} />
        </div>
      </div>
    </div>
  );
}