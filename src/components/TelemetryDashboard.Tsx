# src/components/TelemetryDashboard.tsx
import React, { useState, useEffect } from 'react';

const API = 'http://127.0.0.1:8000';

export default function TelemetryDashboard() {
    const [health, setHealth] = useState<any>(null);
    const [metrics, setMetrics] = useState<any>(null);

    const fetchData = async () => {
        try {
            const [h, m] = await Promise.all([
                fetch(`${API}/telemetry/health`, { headers: { Authorization: 'Basic ' + btoa('coach:juniorclimbs2026') } }).then(r => r.json()),
                fetch(`${API}/telemetry/metrics`, { headers: { Authorization: 'Basic ' + btoa('coach:juniorclimbs2026') } }).then(r => r.json())
            ]);
            setHealth(h);
            setMetrics(m);
        } catch (e) {
            console.error('Telemetry fetch failed');
        }
    };

    useEffect(() => {
        fetchData();
        const interval = setInterval(fetchData, 4000);
        return () => clearInterval(interval);
    }, []);

    if (!health) return <div className="text-zinc-500">Connecting to edge node...</div>;

    return (
        <div className="grid grid-cols-2 gap-6">
            <div className="bg-zinc-900 border border-zinc-800 rounded-3xl p-8">
                <div className="text-emerald-400 text-xs tracking-[2px] mb-4">EDGE NODE HEALTH</div>
                <div className="text-6xl font-semibold tabular-nums mb-2">{health.uptime_seconds}s</div>
                <div className="text-sm text-zinc-400">Uptime • {health.bitnet.running ? 'BITNET LIVE' : 'OFFLINE'}</div>
                <div className="mt-8 space-y-4 text-sm">
                    <div className="flex justify-between"><span>BitNet Device</span><span className="font-mono text-emerald-400">{health.bitnet.device}</span></div>
                    <div className="flex justify-between"><span>Inferences (total)</span><span className="font-mono">{health.bitnet.inferences_total}</span></div>
                    <div className="flex justify-between"><span>CRDT Running</span><span className="font-mono text-emerald-400">{health.crdt.running ? 'YES' : 'NO'}</span></div>
                </div>
            </div>

            <div className="bg-zinc-900 border border-zinc-800 rounded-3xl p-8">
                <div className="text-emerald-400 text-xs tracking-[2px] mb-4">REAL-TIME METRICS</div>
                <div className="text-5xl font-semibold tabular-nums mb-8">{metrics?.bitnet_inferences_per_min?.toFixed(1) || '0.0'}</div>
                <div className="text-sm text-zinc-400 -mt-4 mb-8">Inferences / minute</div>

                <div className="space-y-3 text-sm font-mono">
                    <div className="flex justify-between border-t border-zinc-800 pt-3"><span>CRDT Syncs</span><span>{metrics?.crdt_syncs_total || 0}</span></div>
                    <div className="flex justify-between"><span>Ledger</span><span>{metrics?.ledger_size}</span></div>
                    <div className="flex justify-between"><span>Node ID</span><span className="text-emerald-400">{metrics?.node_id}</span></div>
                </div>
            </div>
        </div>
    );
}