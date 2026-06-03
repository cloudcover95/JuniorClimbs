# src/components/RouteTracker.tsx
import React, { useState, useEffect } from 'react';

const API_BASE = 'http://127.0.0.1:8000';

export default function RouteTracker({ athletes }: { athletes: any[] }) {
    const [routes, setRoutes] = useState<any[]>([]);
    const [selectedAthlete, setSelectedAthlete] = useState<string>('');
    const [selectedRoute, setSelectedRoute] = useState<string>('');
    const [style, setStyle] = useState<string>('Redpoint');
    const [notes, setNotes] = useState<string>('');

    useEffect(() => {
        fetch(`${API_BASE}/api/v1/climbing/routes`)
            .then(res => res.json())
            .then(data => setRoutes(data))
            .catch(e => console.error("Failed to fetch routes", e));
    }, []);

    const logAscent = async () => {
        if (!selectedAthlete || !selectedRoute) return;
        try {
            const res = await fetch(`${API_BASE}/api/v1/climbing/ascents`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    athlete_id: parseInt(selectedAthlete),
                    route_id: parseInt(selectedRoute),
                    style,
                    notes: notes || undefined
                })
            });
            if (res.ok) {
                alert('Ascent logged securely to edge ledger');
                setNotes('');
            }
        } catch (e) {
            alert('Fault logging ascent to offline ledger');
        }
    };

    return (
        <div className="grid grid-cols-12 gap-6">
            <div className="col-span-7 bg-zinc-900 border border-zinc-800 rounded-3xl p-6">
                <div className="text-sm text-zinc-400 mb-4">ACTIVE SECTORS & ROUTES</div>
                <div className="space-y-3 max-h-[60vh] overflow-y-auto pr-2">
                    {routes.map(r => (
                        <div key={r.id} className="bg-zinc-950 border border-zinc-800 p-4 rounded-xl flex justify-between items-center transition-all hover:border-zinc-700 cursor-pointer">
                            <div>
                                <div className="font-medium text-lg">{r.name}</div>
                                <div className="text-xs text-zinc-500 mt-1">{r.sector} • Setter: {r.setter || 'Unknown'}</div>
                            </div>
                            <div className="text-xl font-bold tracking-tighter" style={{ color: r.color }}>{r.grade}</div>
                        </div>
                    ))}
                </div>
            </div>
            <div className="col-span-5 bg-zinc-900 border border-zinc-800 rounded-3xl p-6 flex flex-col">
                <div className="text-sm text-zinc-400 mb-4">LOG ASCENT / ATTEMPT</div>
                <div className="space-y-4 flex-1">
                    <select className="w-full bg-zinc-950 border border-zinc-700 rounded-xl px-4 py-3 text-sm focus:border-emerald-500 focus:outline-none" value={selectedAthlete} onChange={e => setSelectedAthlete(e.target.value)}>
                        <option value="" disabled>Identify Athlete</option>
                        {athletes.map(a => <option key={a.id} value={a.id}>{a.name}</option>)}
                    </select>
                    <select className="w-full bg-zinc-950 border border-zinc-700 rounded-xl px-4 py-3 text-sm focus:border-emerald-500 focus:outline-none" value={selectedRoute} onChange={e => setSelectedRoute(e.target.value)}>
                        <option value="" disabled>Identify Route</option>
                        {routes.map(r => <option key={r.id} value={r.id}>{r.name} ({r.grade})</option>)}
                    </select>
                    <select className="w-full bg-zinc-950 border border-zinc-700 rounded-xl px-4 py-3 text-sm focus:border-emerald-500 focus:outline-none" value={style} onChange={e => setStyle(e.target.value)}>
                        <option value="Flash">Flash</option>
                        <option value="Onsight">Onsight</option>
                        <option value="Redpoint">Redpoint</option>
                        <option value="Attempt">Attempt</option>
                    </select>
                    <textarea 
                        className="w-full bg-zinc-950 border border-zinc-700 rounded-xl px-4 py-3 h-28 resize-none text-sm placeholder:text-zinc-600 focus:border-emerald-500 focus:outline-none" 
                        placeholder="Beta notes, kinematics, or perceived exertion details..." 
                        value={notes} 
                        onChange={e => setNotes(e.target.value)}
                    />
                    <button 
                        onClick={logAscent} 
                        disabled={!selectedAthlete || !selectedRoute} 
                        className="w-full py-4 rounded-2xl bg-emerald-600 hover:bg-emerald-500 disabled:bg-zinc-800 disabled:text-zinc-500 font-medium tracking-tight transition-all active:scale-[0.985] mt-auto"
                    >
                        Commit to CRDT Ledger
                    </button>
                </div>
            </div>
        </div>
    );
}