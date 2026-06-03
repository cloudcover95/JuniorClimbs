# src/App.tsx
import React, { useState, useEffect } from 'react';
import RouteTracker from './components/RouteTracker';
import Dashboard from './components/Dashboard';

interface Product { id: number; sku: string; name: string; category: string; price_cents: number; stock: number; }
interface CartItem { product_id: number; quantity: number; name?: string; price_cents?: number; }

const API = 'http://127.0.0.1:8000';

export default function App() {
  const [tab, setTab] = useState<'dashboard'|'pos'|'athletes'|'routes'>('dashboard');
  const [products, setProducts] = useState<Product[]>([]);
  const [cart, setCart] = useState<CartItem[]>([]);
  const [paymentMethod, setPaymentMethod] = useState<'cash'|'card'|'member'|'crypto'>('cash');
  const [cryptoTx, setCryptoTx] = useState('');
  const [cryptoWallet, setCryptoWallet] = useState('');
  const [athletes, setAthletes] = useState<any[]>([]);
  const [newAthlete, setNewAthlete] = useState({name:'', team:'', age:''});
  const [lastTx, setLastTx] = useState<any>(null);
  const [loading, setLoading] = useState(false);

  const fetchProducts = async () => { const r = await fetch(`${API}/pos/products`); setProducts(await r.json()); };
  const fetchAthletes = async () => { const r = await fetch(`${API}/api/athletes`, {headers: {Authorization: 'Basic ' + btoa('coach:juniorclimbs2026')}}); setAthletes(await r.json()); };

  useEffect(() => {
    if (tab==='pos') fetchProducts();
    if (tab==='athletes' || tab==='routes' || tab==='dashboard') fetchAthletes();
  }, [tab]);

  const addToCart = (p: Product) => {
    setCart(prev => {
      const i = prev.findIndex(x => x.product_id === p.id);
      if (i>=0) { const c=[...prev]; c[i].quantity++; return c; }
      return [...prev, {product_id:p.id, quantity:1, name:p.name, price_cents:p.price_cents}];
    });
  };
  const removeFromCart = (i:number) => setCart(prev => prev.filter((_,idx)=>idx!==i));

  const checkout = async () => {
    if (!cart.length) return; setLoading(true);
    const payload: any = { items: cart.map(c=>({product_id:c.product_id, quantity:c.quantity})), payment_method: paymentMethod };
    if (paymentMethod==='crypto') { payload.crypto_tx_hash = cryptoTx || undefined; payload.crypto_wallet_address = cryptoWallet || undefined; }
    const r = await fetch(`${API}/pos/checkout`, { method:'POST', headers:{'Content-Type':'application/json', Authorization:'Basic '+btoa('coach:juniorclimbs2026')}, body: JSON.stringify(payload) });
    const data = await r.json();
    if (r.ok) { setLastTx(data); setCart([]); setCryptoTx(''); setCryptoWallet(''); fetchProducts(); } else alert(data.detail || 'Checkout failed');
    setLoading(false);
  };

  const createAthlete = async () => {
    if (!newAthlete.name) return;
    await fetch(`${API}/api/athletes`, { method:'POST', headers:{'Content-Type':'application/json', Authorization:'Basic '+btoa('coach:juniorclimbs2026')}, body: JSON.stringify({name:newAthlete.name, team:newAthlete.team||null, age:newAthlete.age?parseInt(newAthlete.age):null}) });
    setNewAthlete({name:'',team:'',age:''}); fetchAthletes();
  };

  const total = cart.reduce((s,i)=>s+(i.price_cents||0)*i.quantity,0);

  return (
    <div className="min-h-screen bg-zinc-950 text-zinc-200 font-sans">
      <div className="border-b border-zinc-800 bg-zinc-900 px-8 py-4 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <div className="w-8 h-8 bg-emerald-600 rounded flex items-center justify-center font-bold text-zinc-950">JC</div>
          <div>
            <div className="font-semibold text-2xl tracking-tighter leading-none">JuniorClimbs</div>
            <div className="text-[10px] text-emerald-500 mt-1 uppercase font-medium">OS Native • Edge Isolated</div>
          </div>
        </div>
        <div className="flex bg-zinc-950 rounded-lg p-1 text-sm border border-zinc-800">
          {(['dashboard','pos','athletes','routes'] as const).map(t => (
            <button key={t} onClick={()=>setTab(t)} className={`px-6 py-1.5 rounded-md ${tab===t?'bg-zinc-800 text-white font-medium shadow-sm':'hover:bg-zinc-900 text-zinc-400'}`}>{t[0].toUpperCase()+t.slice(1)}</button>
          ))}
        </div>
        <div className="text-xs font-mono text-zinc-500 flex items-center gap-2">
          <span className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse"></span>
          CRDT SYNC
        </div>
      </div>

      <div className="max-w-7xl mx-auto p-8">
        {tab==='dashboard' && <Dashboard athletesCount={athletes.length} />}
        
        {tab==='pos' && (
          <div className="grid grid-cols-12 gap-6">
            <div className="col-span-7">
              <div className="text-3xl font-semibold tracking-tight mb-4">Point of Sale</div>
              <div className="grid grid-cols-2 gap-4">
                {products.map(p=>(
                  <div key={p.id} onClick={()=>addToCart(p)} className="bg-zinc-900 hover:bg-zinc-800 border border-zinc-800 rounded-3xl p-6 cursor-pointer active:scale-[0.985] transition-all">
                    <div className="font-medium">{p.name}</div>
                    <div className="text-xs text-zinc-400">{p.sku} • {p.category}</div>
                    <div className="mt-6 flex justify-between items-baseline"><div className="text-4xl font-semibold tabular-nums">${(p.price_cents/100).toFixed(2)}</div><div className="text-emerald-400 text-sm">{p.stock} in stock</div></div>
                  </div>
                ))}
              </div>
            </div>
            <div className="col-span-5 bg-zinc-900 border border-zinc-800 rounded-3xl p-7 flex flex-col">
              <div className="font-medium mb-4 flex justify-between"><span>Cart</span><span className="tabular-nums text-emerald-400">${(total/100).toFixed(2)}</span></div>
              {cart.length===0 && <div className="flex-1 flex items-center justify-center text-zinc-500 text-sm">Tap products to add</div>}
              {cart.length>0 && <div className="space-y-2 flex-1 overflow-auto">{cart.map((c,i)=>(<div key={i} className="flex justify-between bg-zinc-950 rounded-2xl px-5 py-3 text-sm"><div>{c.name} ×{c.quantity}</div><button onClick={()=>removeFromCart(i)} className="text-red-400">×</button></div>))}</div>}
              <div className="mt-auto pt-6 border-t border-zinc-800 space-y-4">
                <select value={paymentMethod} onChange={e=>setPaymentMethod(e.target.value as any)} className="w-full bg-zinc-950 border border-zinc-700 rounded-2xl px-5 py-3 text-sm focus:outline-none focus:border-emerald-500">
                  <option value="cash">Cash</option><option value="card">Card</option><option value="member">Member</option><option value="crypto">Crypto (Brave Wallet)</option>
                </select>
                {paymentMethod==='crypto' && (<><input value={cryptoTx} onChange={e=>setCryptoTx(e.target.value)} placeholder="Brave TX hash (optional)" className="w-full bg-zinc-950 border border-zinc-700 rounded-2xl px-5 py-3 text-sm focus:outline-none focus:border-emerald-500"/><input value={cryptoWallet} onChange={e=>setCryptoWallet(e.target.value)} placeholder="Wallet address" className="w-full bg-zinc-950 border border-zinc-700 rounded-2xl px-5 py-3 text-sm focus:outline-none focus:border-emerald-500"/></>)}
                <button onClick={checkout} disabled={!cart.length||loading} className="w-full py-4 bg-emerald-600 hover:bg-emerald-500 disabled:bg-zinc-800 disabled:text-zinc-600 rounded-2xl font-medium text-lg tracking-tight active:scale-[0.985] transition-all">Checkout • ${(total/100).toFixed(2)}</button>
              </div>
            </div>
          </div>
        )}

        {tab==='athletes' && (
          <div className="grid grid-cols-5 gap-6">
            <div className="col-span-3 bg-zinc-900 border border-zinc-800 rounded-3xl p-7">
              <div className="text-sm text-zinc-400 mb-3">ROSTER</div>
              <div className="space-y-1">
                {athletes.map((a,i)=>(<div key={i} className="flex justify-between py-3 px-4 bg-zinc-950 rounded-2xl text-sm border border-zinc-800/50"><div>{a.name}</div><div className="text-zinc-400">{a.team||'—'} • {a.age||'—'}</div></div>))}
              </div>
            </div>
            <div className="col-span-2 bg-zinc-900 border border-zinc-800 rounded-3xl p-7 flex flex-col">
              <div className="text-sm text-zinc-400 mb-3">NEW ATHLETE</div>
              <input value={newAthlete.name} onChange={e=>setNewAthlete({...newAthlete,name:e.target.value})} placeholder="Name" className="w-full mb-3 bg-zinc-950 border border-zinc-700 rounded-2xl px-5 py-3 focus:outline-none focus:border-emerald-500"/>
              <input value={newAthlete.team} onChange={e=>setNewAthlete({...newAthlete,team:e.target.value})} placeholder="Team" className="w-full mb-3 bg-zinc-950 border border-zinc-700 rounded-2xl px-5 py-3 focus:outline-none focus:border-emerald-500"/>
              <input value={newAthlete.age} onChange={e=>setNewAthlete({...newAthlete,age:e.target.value})} placeholder="Age" type="number" className="w-full mb-4 bg-zinc-950 border border-zinc-700 rounded-2xl px-5 py-3 focus:outline-none focus:border-emerald-500"/>
              <button onClick={createAthlete} className="w-full py-4 bg-white text-zinc-950 hover:bg-zinc-200 rounded-2xl font-medium mt-auto transition-all active:scale-[0.985]">Create Athlete</button>
            </div>
          </div>
        )}

        {tab==='routes' && <RouteTracker athletes={athletes} />}
      </div>

      {lastTx && <div className="fixed bottom-6 right-6 bg-emerald-950 border border-emerald-900 px-6 py-4 rounded-2xl text-emerald-400 text-sm flex items-center gap-4 shadow-xl">TX {lastTx.transaction_id} • {lastTx.payment_method}<button onClick={()=>setLastTx(null)} className="text-emerald-400/60 hover:text-emerald-400 ml-2">×</button></div>}
    </div>
  );
}