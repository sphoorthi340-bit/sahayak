// Fictional incident state. One instance per browser document; no network or persistence.
export class DrillStore {
  constructor(){this.alerts=[];this.nextId=1;this.listeners=new Set();}
  add(){const kinds=['flood','medical'];for(const hazard of kinds){const alert={id:this.nextId++,node_id:`SAMPLE-${hazard}`,hazard,severity:'high',location:hazard==='flood'?'A':'B',source:'demo',received_at:new Date().toISOString(),battery_pct:75,confidence:'medium'};this.alerts.unshift(alert);for(const stream of this.listeners)stream.onmessage?.({data:JSON.stringify(alert)});}return this.alerts;}
  reconnect(){for(const stream of this.listeners){stream.onopen?.();for(const alert of this.alerts)stream.onmessage?.({data:JSON.stringify(alert)});}}
}
