import {strict as a} from 'node:assert';
import {DrillStore} from './store.mjs';
const one=new DrillStore(),two=new DrillStore();let events=[];one.listeners.add({onmessage:e=>events.push(JSON.parse(e.data))});one.add();a.equal(events.length,2);a.equal(new Set(events.map(e=>e.id)).size,2);a.equal(two.alerts.length,0);one.reconnect();a.equal(events.length,4);a.equal(new Map(events.map(e=>[e.id,e])).size,2);console.log('Consecutive reports, reconnect replay and independent store checks pass');
