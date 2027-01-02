const escape=x=>String(x).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const money=n=>'$'+n.toLocaleString('en-US',{maximumFractionDigits:2});
export const costRange=([a,b])=>a===b?money(a):money(a)+'–'+money(b);
export function budgetGroups(budget,field){
 const names=[...new Set(budget.items.map(i=>i[field]))];
 if(field==='category')names.sort((a,b)=>['Plywood','Solid wood & edging','Cabinets','Hardware & installation','Ready-made shelves','Cushion & upholstery','Finishing & paint','Lighting & controls'].indexOf(a)-['Plywood','Solid wood & edging','Cabinets','Hardware & installation','Ready-made shelves','Cushion & upholstery','Finishing & paint','Lighting & controls'].indexOf(b));
 return names.map(name=>{
  const items=budget.items.filter(i=>i[field]===name);const total=['low','high'].map(k=>Math.round(items.reduce((s,i)=>s+i[k],0)*100)/100);
  return `<section class="budget-group"><div class="budget-group-heading"><h3>${escape(name)}</h3><strong>${costRange(total)}</strong></div><table class="budget-items"><thead><tr><th>Item</th><th>${field==='category'?'Use':'Category'}</th><th>Quantity</th><th>Estimate</th></tr></thead><tbody>${items.map(i=>`<tr data-budget-item="${escape(i.id)}"><td><strong>${i.url?`<a href="${escape(i.url)}">${escape(i.item)} ↗</a>`:escape(i.item)}</strong><small>${escape(i.note)}</small></td><td data-label="${field==='category'?'Use':'Category'}">${escape(i[field==='category'?'use':'category'])}</td><td data-label="Quantity">${escape(i.quantity)}</td><td data-label="Estimate">${costRange([i.low,i.high])}</td></tr>`).join('')}</tbody></table></section>`;
 }).join('');
}
