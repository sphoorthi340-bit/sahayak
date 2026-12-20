import {DrillStore} from './store.mjs';
export const OFFLINE=import.meta.env.VITE_SHOWCASE_DEMO==='true';
export const DEMO=OFFLINE||import.meta.env.VITE_HOSTED_DEMO==='true';
export const drill=new DrillStore();
export class AlertStream {
  constructor(url){if(!OFFLINE)return new EventSource(url);drill.listeners.add(this);queueMicrotask(()=>this.onopen?.());}
  close(){drill.listeners.delete(this);}
}
export async function apiFetch(url,options){
  if(!OFFLINE)return fetch(url,options);
  const path=new URL(url,location.origin).pathname;
  const json=data=>Promise.resolve(new Response(JSON.stringify(data),{headers:{'Content-Type':'application/json'}}));
  if(path==='/alerts')return json({alerts:drill.alerts});
  if(path==='/demo'){drill.add();return json({status:'started'});}
  if(path.startsWith('/instructions/'))return json({response:'[Offline drill · sample instructions] 1. Inspect the fictional incident and its source label.\n2. Switch roles to compare the same reports.\n3. Reset when finished. This is not an emergency service.'});
  if(path==='/situation')return json({analysis:'Fictional browser drill. These reports were created locally; no model or hardware is connected.',alert_count:drill.alerts.length,max_severity:drill.alerts.length?'high':'none',type_breakdown:Object.fromEntries(['flood','medical'].map(h=>[h,drill.alerts.filter(a=>a.hazard===h).length]))});
  if(path==='/nodes/status')return json({nodes:[]});
  return new Response(JSON.stringify({error:'Unavailable in offline drill'}),{status:404});
}
