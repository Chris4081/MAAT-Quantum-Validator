"use strict"
const $=s=>document.querySelector(s), $$=s=>[...document.querySelectorAll(s)]
let lang=localStorage.lang==='en'?'en':'de', light=localStorage.theme==='light'
const T=(de,en)=>lang==='de'?de:en,esc=s=>String(s??'').replace(/[<>&"']/g,t=>({'<':'&lt;','>':'&gt;','&':'&amp;','"':'&quot;',"'":'&#39;'}[t]))
const fmt=(x,n=6)=>x==null?'—':Number(x).toFixed(n), pretty=x=>esc(JSON.stringify(x,null,2))
const paths=['M3 3h7v7H3z M14 3h7v7h-7z M3 14h7v7H3z M14 14h7v7h-7z','M2 12h4l4-9 4 18 4-9h4','M8 3H4v18h4 M16 3h4v18h-4 M9 9h1m4 0h1m-6 6h1m4 0h1','M3 3v18h18 M6 16l5-6 4 3 6-8','M4 8l8-5 8 5-3 12H7z M4 8l13 12-5-17-5 17L20 8H4','M18 4H6l7 8-7 8h12','M8 3h8m-6 0v7L4 19q-1 2 2 2h12q3 0 2-2l-6-9V3M8 14h8','M12 2l8 3v7q0 6-8 10-8-4-8-10V5z M8 12l3 3 5-6','M12 6Q8 3 2 5v14q6-2 10 1 4-3 10-1V5q-6-2-10 1v14','M12 3v12m-5-5 5 5 5-5M4 16v5h16v-5','M3 6h18M3 12h18M3 18h18','M16 12a4 4 0 1 1-8 0 4 4 0 1 1 8 0M12 1v3m0 16v3M1 12h3m16 0h3M4 4l2 2M18 18l2 2M4 20l2-2M18 6l2-2','M21 14A9 9 0 0 1 10 3a9 9 0 1 0 11 11','M5 19 19 5M6 5h13v13','M4 12l5 5L20 6','M3 12h18M13 4l8 8-8 8']
paths.push('M6 3H3v18h3M18 3h3v18h-3M8 8h.1M16 16h.1M15 5v6M12 8h6M5 16h6')
const icon=i=>`<svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="${paths[i]}"/></svg>`
function names(){return ['Dashboard',T('Quantenzustand','Quantum State'),T('Dichtematrizen','Density Matrices'),'Purity Explorer',T('Paarstruktur','Pair Structure'),T('Schranken','Mathematical Bounds'),'Counterexample Lab',T('Lean-Verifikation','Lean Verification'),T('Publikationen','Research Papers'),T('Export & Berichte','Export & Reports'),T('Pfaffian-Profil','Pfaffian Profile')]}
function examples(){return {phases:T('Zwei Phasendrehungen','Two phase rotations'),limit:T('Ausgeschlossene Grenze','Excluded endpoint'),extremal:T('Paarmaximum','Pair maximum'),slater:'Slater',yang:'Yang',comparison:T('Vergleichszustand A','Comparison A'),random:T('Zufällige Vierform','Random four-form'),invalid:T('Ungültige Matrix','Invalid matrix'),violation:T('Affine Verletzung','Affine violation'),scalar:T('Skalarer Kandidat','Scalar candidate'),uncertain:T('Mit Messfehler','Measurement uncertainty'),mixed:T('Gemischter Zustand','Mixed state')}}
const ids=['home','state','density','explore','pairs','bounds','lab','lean','papers','export','pfaffian']
let page=Math.max(0,ids.indexOf(location.hash.slice(1))),info,r,current='',job=null,timer,filter='',comparison=null
const choices=(obj,val)=>Object.entries(obj).map(([v,l])=>`<option value="${esc(v)}" ${String(val)===v?'selected':''}>${esc(l)}</option>`).join('')
const nav=(i,s=icon(13),cls='ghost')=>`<button data-go="${i}" class="${cls}" aria-label="${names()[i]}">${s}</button>`
const badge=s=>`<span class="tag ${s.toLowerCase().split(' ')[0]}">${esc(s)}</span>`
function notify(e){let a=$('#toast');a.textContent=e.message||String(e);a.hidden=false;clearTimeout(timer);timer=setTimeout(()=>a.hidden=true,7000)}
window.addEventListener('unhandledrejection',e=>notify(e.reason))
async function api(url,data,blob=false,method=data?'POST':'GET'){
 const resp=await fetch('/api/'+url,{method,headers:data instanceof File?{}:{'Content-Type':'application/json'},body:data instanceof File?data:JSON.stringify(data)})
 if(!resp.ok){const a=await resp.json();throw Error(a.error||JSON.stringify(a.detail))}
 return blob?resp.blob():resp.json()
}
function download(blob,name){const a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(a.href),10000)}
async function load(data,label='',dest=page){
 const next=await api('validate',data)
 if(pfPreset==='sector')pfSelect('arc');current=label;r=next;filter='';comparison=null;go(dest)
}
function go(i){page=i;history.replaceState(null,'','#'+ids[i]);document.body.classList.remove('open');render();window.scrollTo(0,0);if(i===10&&pfPreset&&!pfReport)pfCompute()}
function render(){
 document.documentElement.lang=lang
 document.documentElement.classList.toggle('light',light)
 $('#rail').innerHTML=`<div class="logo"><img width="39" src="mark.svg" alt=""><div><b>MAAT</b><small>Quantum Validator</small></div></div><nav>${[0,1,2,3,4,10,5,6,7,8,9].map(i=>([0,5,8].includes(i)?'<div class="group">'+({0:T('Analyse','Analysis'),5:T('Forschung','Research'),8:T('Material','Resources')})[i]+'</div>':'')+nav(i,icon(i===10?16:i)+names()[i],i===page?'active':'')).join('')}</nav><div class="railfoot"><b>MQV &nbsp; v${info.version}</b><small>Christof Krieg · 2026</small></div>`
 $('#top').innerHTML=`<div class="mobile"><button class="ghost" id="menu" aria-label="Menu">${icon(10)}</button></div><span class="crumb">MQV &nbsp; /</span><strong>${names()[page]}</strong><span class="live spread">${T('Lokal aktiv','Local session')}</span><div class="lang">${['de','en'].map(l=>`<button class="${lang===l?'selected':''}" data-lang="${l}">${l.toUpperCase()}</button>`).join('')}</div><button id="theme" class="ghost" aria-label="${T('Farbschema wechseln','Toggle theme')}">${icon(light?12:11)}</button>`
 const title=page===0?T('Zustandsanalyse','State analysis'):names()[page]
 const sub=[T('Vier Fermionen','Four fermions'),r.d+' '+T('Orbitale','orbitals'),({state:T('Vierform','Four-form'),pairs:T('Fünf Paare','Five pairs'),measure:T('Messwerte','Measurements'),density:T('Marginalen','Marginals')})[r.kind],r.pure?T('Rein','Pure'):T('Gemischt oder unbekannt','Mixed or unknown')].join(' · ')
 const example=`<select id="example" aria-label="${T('Beispiel','Example')}">${choices({'':T('Eigene Daten','Custom data'),...examples()},current)}</select>`
 const heading=`<div class="row head"><div><h1>${title}</h1><p>${page===10?T('Reelle und komplexe Matrizen · unabhängig vom Reinheitstest','Real and complex matrices · independent of the purity test'):[5,7,8].includes(page)?'Mathematical Consistency Checks for Fermionic Quantum States':sub}</p></div><div class="inline">${[0,1,2,3,4,9].includes(page)?example:''}${page<5?nav(9,icon(9)+T('Exportieren','Export'),'primary'):''}</div></div>`
 $('#view').innerHTML=heading+'<div class="stack">'+[dashboard,states,densities,explorer,pairs,()=>catalog(false),lab,()=>catalog(true),papers,reports,pfPage][page]()+'</div><footer>'+T('Notwendige Bedingungen allein belegen keine physikalische Realisierbarkeit. Python-Auswertung mit numerischen und rationalen Prüfungen.','Necessary conditions alone do not establish representability. Python evaluation with numerical and rational checks.')+'</footer>'
 if($('#example'))$('#example').onchange=e=>{if(e.target.value)load(info.examples[e.target.value],e.target.value,([1,2].includes(page)?0:page));else go(1)}
 wire()
}
function stats(){
 const val=k=>{let s=r.exact['p'+k];return s&&s.length<21?s:'tr(γ'+(k===1?'₁':'₂')+'²)'}
 const counts=r.counts
 return '<div class="stats">'+[
 [T('Einteilchenreinheit','One-body purity'),fmt(r.purity_1),val(1),'p₁',1],
 [T('Zweiteilchenreinheit','Two-body purity'),fmt(r.purity_2),val(2),'p₂',2],
 [r.d===10?T('Abstand zur affinen Grenze','Affine margin'):T('Abstand zur Grenze','Boundary margin'),fmt(r.distance),r.affine_defect!=null?'D = '+fmt(r.affine_defect):'bound − p₂','Δ',3],
 [T('Prüfergebnisse','Check results'),(counts.PASS||0)+' / '+r.checks.length,T('bestanden · gesamt','passed · total'),'PASS',7]].map(([label,v,f,k,i],idx)=>`<section class="box stat"><div class="row"><p>${label}</p><span class="${idx===1?'gold':'teal'}">${icon(i)}</span></div><div class="value ${idx===2&&r.distance!=null&&r.distance>=0?'teal':''}">${v}</div><div class="row"><span class="num">${esc(f)}</span>${idx===3?'<span class="'+(counts.FAIL?'bad':'teal')+'">'+(counts.FAIL||0)+' FAIL</span>':'<b class="'+(idx===1?'gold':'muted')+'">'+k+'</b>'}</div></section>`).join('')+'</div>'
}
function graph(){
 if(!r.pair)return `<div class="notice">${T('Keine explizite Paarstruktur in dieser Basis.','No explicit pair structure in this basis.')}</div><button data-example="extremal">${examples().extremal} ${icon(15)}</button>`
 const xy=[[90,40],[210,40],[249,148],[150,216],[51,148]]
 let edges='',nodes='',k=0
 const weights=r.pair.weights,mx=Math.max(...weights)
 for(const [i,[x,y]] of xy.entries()){
 for(let j=i+1;j<5;j++){
 const z=weights[k++],best=z>0&&z===mx
 edges+=`<line x1="${x}" y1="${y}" x2="${xy[j][0]}" y2="${xy[j][1]}" stroke="var(--${best?'gold':'teal'})" stroke-width="${.6+5*Math.sqrt(z/mx)}" stroke-opacity="${z?.47+.53*Math.sqrt(z/mx):.07}"><title>${i+1}–${j+1}   |z|² = ${fmt(z,8)}</title></line>`
 }
 const a=r.pair.degrees[i], color=a===Math.max(...r.pair.degrees)?'gold':'teal'
 nodes+=`<g transform="translate(${x} ${y})" fill="var(--${color})"><title>${T('Besetzung','Occupation')} ${fmt(a)}</title><circle r="23" opacity=".1"/><circle r="17" stroke="currentColor" style="color:var(--${color})" fill="var(--panel)" stroke-width="1.6"/><text text-anchor="middle" y="5" font-size="14" font-weight="600">${i+1}</text></g>`
 }
 return `<svg class="graph" role="img" aria-label="K5" viewBox="0 0 300 246">${edges+nodes}</svg><div class="legend"><span><b class="gold">━</b>max |z|² = ${fmt(mx,4)}</span><span><b class="teal">●</b> ${T('Orbitalpaar','Orbital pair')}</span></div>`
}
function pairbox(){return `<section class="box chartbox"><div class="row"><h2>${names()[4]}</h2>${nav(4)}</div>${graph()}<p class="subline">${r.pair?T('Die Linienstärke zeigt das Gewicht der jeweiligen Paaramplitude.','Line width encodes the squared modulus of each pair amplitude.'):T('Eine unitäre Transformation kann die Paarstruktur verdecken.','Orbital rotations can hide pair structure.')}</p></section>`}


const low=[0,0,0,0,.25,.25,1/6,1/7,1/8,1/9,.1]
function ceiling(p,d){
 if(d<8)return (32*p-2)/36
 if(d===9&&p<.125)return (32*p-2+(5+Math.sqrt(Math.max(0,1152*p-128)))**2/81)/36
 return d===10?(1+20*p)/36:2*p/3
}
const X=x=>54+(x-.1)*3300,Y=y=>259-(y-.02)*1420
function plot(){
 const d=r.d,a=low[d], x=X(r.purity_1),y=Y(r.purity_2), P=7/54,Q=89/972
 const curve=k=>Array.from({length:201},(_,i)=>{const p=low[k]+(.25-low[k])*i/200;return X(p)+','+Y(ceiling(p,k))}).join(' ')
 let s=`<defs><pattern id="hash" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(35)"><path d="M0 0 V7" stroke="var(--red)" stroke-opacity=".27"/></pattern><linearGradient id="wash" x1="0" x2="0" y1="0" y2="1"><stop stop-color="var(--teal)" stop-opacity=".16"/><stop offset="1" stop-color="var(--teal)" stop-opacity=".01"/></linearGradient></defs>`
 const text=(x,y,t,c='dim',al='middle')=>`<text x="${x}" y="${y}" fill="var(--${c})" text-anchor="${al}" font-size="12">${t}</text>`
 for(let i=0;i<6;i++){let p=.1+.03*i;s+=`<path d="M${X(p)} 18V259" stroke="var(--line)"/>`+text(X(p),280,fmt(p,2))}
 for(let i=0;i<5;i++){let q=.02+.04*i;s+=`<path d="M54 ${Y(q)}H549" stroke="var(--line)"/>`+text(42,Y(q)+4,fmt(q,2),'dim','end')}
 s+=text(26,12,'p₂','fg')+text(575,281,'p₁','fg')
 s+=`<polygon points="54,18 549,18 549,${Y(1/6)} ${curve(d).split(' ').reverse().join(' ')} ${X(a)},259 54,259" fill="url(#hash)"/>`
 if(d<8)s+=`<polygon points="${curve(d)} 549,259 ${X(a)},259" fill="url(#hash)"/>`
 else s+=`<polygon points="${curve(d)} 549,259 ${X(a)},259" fill="url(#wash)"/>`
 if(d===10)s+=`<polyline fill="none" stroke="var(--blue)" stroke-width="1.6" stroke-dasharray="5 5" points="${curve(9)}"/>`
 s+=`<polyline fill="none" stroke="var(--teal)" stroke-width="2.5" points="${curve(d)}"/>`
 const dot=(p,q,t,dx,dy,c='teal')=>`<circle cx="${X(p)}" cy="${Y(q)}" r="4.3" fill="var(--${c})" stroke="var(--panel)" stroke-width="1.5"/>`+text(X(p)+dx,Y(q)+dy,t,c,dx<0?'end':'start')
 s+=dot(.25,1/6,'Slater',-10,-9)
 if(d>=8)s+=text(406,211,T('Offener Prüfbereich','Unresolved region'))
 if(d===10){
 s+=text(155,57,T('Ausgeschlossen','Excluded'),'red')+dot(.1,1/12,'Yang',8,20)+dot(P,65/972,'A',12,6,'blue')
 s+=`<path d="M${X(P)} 259V${Y(Q)}h-${X(P)-54}" stroke="var(--gold)" fill="none" stroke-dasharray="3 5" opacity=".6"/>`+dot(P,Q,'89/972',18,8,'gold')
 }else if(d>=8)s+=dot(a,ceiling(a,d),d===9?'151/2916':'1/12',8,18)
 let outside=false
 if(r.purity_1!=null&&r.purity_2!=null){
 outside=x<53.99||x>549.01||y<18||y>259
 let [u,v]=r.uncertainty
 if(!outside)s+=`<g stroke="var(--gold)"><path d="M${Math.max(x-u*3300,54)} ${y}H${Math.min(x+u*3300,549)} M${x} ${Math.max(18,y-v*1420)}V${Math.min(259,y+v*1420)}" stroke-width="3"/><circle cx="${x}" cy="${y}" r="14" fill="var(--gold)" opacity=".15"/><circle cx="${x}" cy="${y}" r="9" fill="none" stroke-width="1.5"/><circle cx="${x}" cy="${y}" r="4.4" fill="var(--gold)"/></g>`
 }
 return `<section class="box chartbox"><div class="row"><h2>Purity Explorer</h2><div class="inline"><span class="tag">d = ${d}</span>${page===0?nav(3):''}</div></div><div class="plot"><svg id="plot" viewBox="0 0 590 294" role="img" aria-label="p1 / p2">${s}</svg><output hidden></output></div><div class="legend"><span><b class="teal">━</b>${d===10?T('Affine Grenze','Affine bound'):T('Exaktes Maximum','Exact maximum')}</span>${d===10?'<span><b class="blue">┄</b>d = 9</span>':''}<span><b class="gold">◉</b>${T('Aktueller Wert','Current value')}</span><span><b class="bad">///</b>${T('Ausgeschlossen','Excluded')}</span></div><p class="subline">${outside?T('Messpunkt außerhalb der Achsen. ','Point outside the axes. '):''}${!r.pure?T('Nur Referenz für reine Zustände.','Pure-state reference only.'):d===10?T('89/972 ist im Paarmodell scharf. Das freie Maximum bei p₁ = 7/54 ist offen.','89/972 is sharp for pairs. The unrestricted maximum at p₁ = 7/54 is open.'):T('Schraffur für reine Zustände. Nicht alle Ausschlüsse sind dargestellt.','Hatching applies to pure states. Some exclusions are omitted.')}</p></section>`
}
const deutsch={norm:'Zustandsnorm',anti:'Antisymmetrie',trace:'Spur',herm:'Hermitizität',psd:'Positivität',pauli:'Pauli-Prinzip',one:'Einteilchenbereich',two:'Zweiteilchenbereich',partial:'Partielle Spur',natural:'Besetzungen',entropy:'Entropie (nats)',wedge:'Äußeres Quadrat',hole:'Teilchen-Loch-Dualität',affR:'Affine Schranke · reell',aff:'Affine Schranke · komplex',eq:'Gleichheit · reell',eqC:'Gleichheit · komplex',small:'Vier bis sieben Orbitale',eight:'Gerade für acht und neun Orbitale',nine:'Gekrümmter Ast für neun Orbitale',pair:'Exaktes Paarmaximum',gap:'28 Quadrate',phase:'Phasendefekt',spec:'Paarspektrum',phases:'Gleichheitsphasen',cross:'Lokale Zweigkreuzung',conjecture:'Freies Maximum',target:'Frühere Grenze 91',global:'Strikte globale Grenze',window:'Freies Maximum im Intervall',bridge:'Früherer geometrischer Beweis',cauchy:'Verlust in 21 Kanälen',mismatch:'Gemischte Kanäle',jointPhase:'Gemeinsame Schnittphasen',pfProfile:'Pfaffian-Profil und Winkel',pfZero:'Steigung am Nullniveau',pfLow:'Zu kleiner Rang',pfDim:'Lineare Nullerkennung',upperC:'Komplexe Obergrenze',edge:'Ungerade Sektoren',occ:'Ky-Fan-Summe',block:'Projektion',mass:'Führender Block',defect:'Gemeinsamer Defekt',delete:'Löschabschätzung',polar:'Polarungleichung',stability:'Polare Stabilität',signed:'Orientierung',lab:'Numerische Suche',wpos:'Untere Schranke aus dem Keilprodukt',gram1:'Gegenprobe γ₁',gram2:'Gegenprobe γ₂',axis:'Löschung einer Achse'}
function rule(t){return esc(T(deutsch[t.id]||t.name.replace('Real ceiling','Reelle Obergrenze').replace('Conditional ceiling','Bedingte Obergrenze').replace('Scalar test','Skalarer Test'),t.name))}
function rank(t){if(t.status==='FAIL')return -1;let i=['global','affR','aff','pair','gap','phase'].indexOf(t.id);return i>=0?i:6+['INCONCLUSIVE','RESEARCH','PASS','NOT APPLICABLE'].indexOf(t.status)}
function checks(){
 return `<section class="box"><div class="row"><h2>${T('Mathematische Prüfungen','Mathematical checks')}</h2><select id="filter" aria-label="Status">${choices({'':T('Alle Ergebnisse','All outcomes'),...Object.fromEntries(Object.entries(r.counts).map(([k,v])=>[k,k+' ('+v+')']))},filter)}</select></div><div class="scroll"><table><thead><tr>${[T('Bedingung','Condition'),T('Nachweis','Evidence'),T('Reserve','Margin'),T('Ergebnis','Outcome')].map(x=>'<th>'+x+'</th>').join('')}</tr></thead><tbody>${r.checks.filter(t=>!filter||t.status===filter).sort((a,b)=>rank(a)-rank(b)).map(t=>`<tr><td><a href="#bounds" data-rule="${t.id}">${rule(t)}</a><small>${esc(lang==='de'?info.rules[t.id].formula:t.note||info.rules[t.id].formula)}</small></td><td><small>${t.proof}</small></td><td class="num">${t.margin==null?'—':Number(t.margin).toPrecision(5)}</td><td>${badge(t.status)}</td></tr>`).join('')}</tbody></table></div></section>`
}
const details=(n,x)=>`<details><summary>${esc(n)}</summary><pre>${pretty(x)}</pre></details>`
function dashboard(){return stats()+globalWindow()+`<div class="charts">${plot()}${pairbox()}</div>`+channelBox()+checks()+`<section class="box">${details(T('Normierung','Normalization'),r.normalization)}${details(T('4+6-Zerlegung und Polarform','4+6 decomposition and polar form'),r.blocks)}${details(T('Teilchen und Löcher','Particles and holes'),r.hole)}${details(T('Einzelne Achsen','Individual axes'),r.deletion)}${details(T('Reinheiten und Intervall','Purities and interval'),[r.exact,r.affine_interval])}</section>`}


const input=(id,n,v='',type='text')=>`<label>${n}<input id="${id}" type="${type}" value="${esc(v)}"></label>`
const select=(id,n,a,v)=>`<label>${n}<select id="${id}">${choices(a,v)}</select></label>`
const toggle=(id,n,v)=>`<label class="inline"><input type="checkbox" id="${id}" ${v?'checked':''}>${n}</label>`
const dim=(d=r.d,lo=4)=>select('d',T('Orbitale d','Orbitals d'),Object.fromEntries(Array.from({length:11-lo},(_,i)=>[i+lo,i+lo])),d)
const file=(id,n)=>`<label>${n} · JSON / CSV / NPY / NPZ<input class="upload" id="${id}" type="file" accept=".json,.csv,.npy,.npz"></label>`
const submit=()=>`<div class="inline"><button class="primary" id="run">${icon(14)} ${T('Prüfen','Validate')}</button><small>${T('Nur auf diesem Gerät','Only on this device')}</small></div>`
function states(){
 const a=r.inputs.amplitudes?r.inputs:info.examples.extremal
 return `<section class="box stack"><h2>${T('Vierform eingeben','Enter a four-form')}</h2><div class="formgrid">${dim(a.d)}${select('kind',T('Darstellung','Representation'),{state:T('Slater-Basis / Tensor','Slater basis / tensor'),pairs:T('Fünf Paare','Five pairs')},a.kind)}${file('vector',T('Importieren','Import'))}</div><label>${T('Amplituden','Amplitudes')}<textarea id="amp" spellcheck="false">${esc(JSON.stringify(a.amplitudes))}</textarea></label><p>${T('Aufsteigende Indizes in lexikographischer Reihenfolge. Komplexe Zahlen als Zeichenfolge, z. B. "1-2j". JSON-Objekte mit kind werden vollständig ausgewertet.','Increasing indices in lexicographic order. Quote complex values such as "1-2j". Full JSON objects with kind override form settings.')}</p>${toggle('normalize',T('Explizit durch die Slater-Norm teilen','Explicitly divide by the Slater norm'),a.normalize)}${submit()}</section>${projection()}`
}
function projection(){
 return `<section class="box stack"><h2>${T('Projektionsverlust','Projection loss')}</h2><p>${T('Welche Information geht beim Übergang zu γ₁ verloren? Vergleiche zwei reine Zustände in derselben Basis.','Which information does γ₁ discard? Compare two pure states in one basis.')}</p><div class="formgrid">${['left','right'].map((k,i)=>select(k,i?'B':'A',{...Object.fromEntries(Object.entries(examples()).filter(([k])=>['state','pairs'].includes(info.examples[k].kind))),...(['pairs','state'].includes(r.kind)?{active:T('Aktuelle Eingabe','Current input')}:{})},i?'comparison':'extremal')).join('')}<button id="compare">${T('Vergleichen','Compare')}</button></div><div id="differences"></div></section>`
}
function densities(){
 const data=r.kind==='density'?r.inputs:r.matrices
 return `<section class="box stack"><h2>${T('Reduzierte Dichtematrizen','Reduced density matrices')}</h2><div class="formgrid">${dim()}${select('trace1',T('Spur γ₁','Trace γ₁'),{1:1,4:4},data.trace1)}${select('trace2',T('Spur γ₂','Trace γ₂'),{1:1,6:6,12:12},data.trace2)}</div>
 ${toggle('ordered',T('Geordnete Paare in d² × d²','Ordered pairs in d² × d²'),data.ordered)}<div class="grid">${[1,2].map(k=>`<div class="stack">${file('file'+k,'γ'+k)}<label>γ${k}<textarea id="gamma${k}" spellcheck="false">${esc(data['gamma'+k]?JSON.stringify(data['gamma'+k]):'')}</textarea></label></div>`).join('')}</div>
 <p>${T('Mindestens eine Matrix. Für eine neue Einzelprüfung das jeweils andere Feld leeren. JSON oder Zeilen mit Komma als Trennzeichen.','Supply one or both. Clear the other field for a single matrix. Paste JSON or comma-separated rows.')}</p>${toggle('pure',T('Reinen Ausgangszustand voraussetzen','Assume a pure parent state'),data.pure||false)}${submit()}</section><section class="box stack"><h2>${T('Letzte Auswertung','Last analysis')}</h2>${r.occupations.map((v,i)=>`<div class="bars"><span>t${i+1}</span><div class="bar"><i style="width:${Math.max(0,Math.min(100,v*100))}%"></i></div><span class="num">${fmt(v)}</span></div>`).join('')}${details(T('Spektren','Spectra'),r.spectra)}${details(T('Entropien in nats','Entropies in nats'),r.entropy)}</section>`
}
function explorer(){
 const m=r.kind==='measure'?r.inputs:{},p=k=>m['p'+k]??((r.exact['p'+k]?.length||100)<25?r.exact['p'+k]:r['purity_'+k]??'')
 return `<section class="box stack"><div class="row"><h2>${T('Direkte Messwerte','Direct measurements')}</h2><small>${T('Brüche oder Dezimalpunkt','Fractions or decimal point')}</small></div>
 <div class="formgrid">${input('N','N',4,'number')}${dim()}${input('p1','p₁',p(1))}${input('p2','p₂',p(2))}${input('u1','± p₁',m.u1||0)}${input('u2','± p₂',m.u2||0)}</div>
 <div class="formgrid">${input('occ',T('Besetzungen, Summe 4 (optional)','Occupations, sum 4 (optional)'),m.occupations?.join(', ')||'')}${select('field',T('Körper','Field'),{complex:'ℂ',real:'ℝ'},m.field)}${file('measure',T('Messreihe','Measurement'))}</div>
 ${toggle('pure',T('Reinen Ausgangszustand voraussetzen','Assume a pure parent state'),r.pure)}${submit()}</section>${stats()}${globalWindow()}${plot()}${r.affine_interval.length?'<p>D ∈ ['+r.affine_interval.map(x=>fmt(x,9)).join(', ')+']</p>':''}${checks()}`
}
function pairs(){
 let k=0,rows=''
 if(r.pair)for(let i=1;i<=5;i++)for(let j=i+1;j<=5;j++){
 rows+=`<tr><td>${i} – ${j}</td><td class="num">${esc(r.pair.amplitudes[k])}</td><td class="num">${fmt(r.pair.weights[k++],8)}</td></tr>`
 }
 return `<div class="grid">${pairbox()}<section class="box stack"><h2>${T('Zertifikat mit 28 Quadraten','28-square certificate')}</h2><div class="big gold">p₂ ≤ 89/972</div><p>${T('Erfordert zehn Amplituden auf fünf disjunkten Paaren, Norm eins und exakt p₁ = 7/54. Gleichheit bis auf Orbitalunitäre bei Gewichten 1/2 und neunmal 1/18 mit kompatiblen Phasen.','Requires ten amplitudes on five disjoint pairs, norm one and exact p₁ = 7/54. Equality up to orbital unitaries at one weight 1/2 and nine weights 1/18 with compatible phases.')}</p><p>Σ [(18y − 1)(2y − 1)]² ≤ 9720 (89/972 − p₂)</p>
 ${r.slice&&r.pair?`<div class="num">LHS = ${fmt(r.pair.loss,9)}<br>LHS + 1080 Π = ${fmt(r.pair.enhanced,9)}<br>RHS = ${fmt(r.pair.rhs,9)}</div>`:badge('NOT APPLICABLE')}${nav(1,T('Amplituden bearbeiten','Edit amplitudes')+icon(15),'')}</section></div>${rows?'<div class="box scroll"><table><thead><tr><th>ij</th><th>z</th><th>y = |z|²</th></tr></thead><tbody>'+rows+'</tbody></table></div>':''}${phaseBox()}${projection()}`
}
function catalog(lean){
 const rules=Object.values(info.rules).filter(t=>!lean||t.theorem)
 return `<section class="box stack"><h2>${lean?'Lean 4.24.0 · Mathlib':T('Verzeichnis der Bedingungen','Catalogue of conditions')}</h2><p>${lean?T('Die Nachweise gelten für die in Lean definierten Koordinaten. Bedingte Sätze benötigen weitere geometrische Voraussetzungen. Den lokalen Neubau beschreibt README.md.','Proofs concern the coordinates defined in Lean. Conditional theorems require additional geometry. See README.md for a local rebuild.'):T('Geprüfte Bedingungen und Forschungsziele mit Originalformeln. Die affine Gleichheit tritt bei Slater- und Yang-Zuständen auf.','Checks and research targets with original formulas. Affine equality occurs on Slater and Yang orbits.')}</p><div class="inline">${lean?'<a class="button" href="/api/core">'+icon(9)+'Lean log</a>':''}<a class="button" href="/api/registry">${icon(9)} JSON</a></div>
 <div class="formgrid">${input('find',T('Suchen','Search'))}${select('proof',T('Nachweisstatus','Evidence'),{'':T('Alle','All'),...Object.fromEntries(rules.map(t=>[t.status,t.status]))},'')}</div><small id="found">${rules.length}</small></section>
 <div class="box" id="theorems">${rules.map(t=>`<details data-id="${t.id}"><summary>${badge(t.status)} <b>${rule(t)}</b> · ${esc(t.formula)}</summary><h3>${esc(t.id)} · ${esc(t.field)}</h3><p>${esc(t.domain)}</p><p>${esc(t.reference)} · ${esc(t.checked)}</p>${t.theorem?`<p>${esc(t.module)} · ${esc(t.theorem)}</p><pre>${esc(t.statement)}</pre><small>${esc(t.axioms||'—')} · ${esc(t.commit||T('Lokaler Entwurf','Local draft'))}</small>`:''}</details>`).join('')}</div>`
}
function papers(){
 const titles=['A Sharp Affine Purity Bound for Four Fermions in Ten Orbitals','An Exact Two-Particle Purity Maximum in the Five-Pair Model','A Transverse Crossing of Two Local Purity Maxima for Four Fermions','Two-Particle Purity for Four Fermions in Nine and Ten Orbitals','Exact Gradient Profiles and Sharp Projective Distances for Pfaffians of Alternating Gram Matrices']
 return `<div class="grid papers">${info.papers.map((s,i)=>`<section class="box"><span class="gold">0${i+1} &nbsp; / &nbsp; PDF</span><h2>${titles[i]}</h2><p>Christof Krieg · 2026 · CC BY 4.0</p><a class="button" href="papers/${encodeURIComponent(s)}" target="_blank" rel="noopener">${T('Lesen','Read')} ${icon(13)}</a></section>`).join('')}</div><a href="https://github.com/Chris4081/MAAT-SO10-Lean" target="_blank" rel="noopener noreferrer">MAAT-SO10-Lean ↗</a>`
}
function reports(){
 return stats()+`<section class="box stack"><h2>${T('Prüfbericht herunterladen','Download report')}</h2><p>${T('Der englische Bericht enthält die vollständige Eingabe und die Annahmen der verwendeten Sätze. JSON enthält außerdem die berechneten Matrizen und Satztypen.','English reports include all input data and theorem assumptions. JSON also includes calculated matrices and statement types.')}</p><div class="inline">${['pdf','json','csv','md','tex'].map((f,i)=>`<button data-report="${f}" class="${i?'':'primary'}">${icon(9)} ${['PDF','JSON','CSV','Markdown','LaTeX'][i]}</button>`).join('')}</div>${details(T('Eingabedaten','Input'),r.inputs)}</section>`
}


function lab(){
 const cfg=job?.config||{}
 return `<div class="notice">${T('Die Suche erzeugt Vierformen. Ein kleiner Zielfehler lässt die exakte Nebenbedingung offen. 89/972 ist im freien Raum eine Vermutung.','Search returns four-forms. A small residual leaves exact feasibility unresolved. 89/972 is conjectural in the unrestricted space.')}</div>
 <section class="box stack"><h2>${T('Suche bei festem p₁','Search at fixed p₁')}</h2><div class="formgrid">${dim(cfg.d||10,6)}${input('target',T('Ziel p₁','Target p₁'),cfg.target||'7/54')}${select('field',T('Körper','Field'),{complex:'ℂ',real:'ℝ'},cfg.field)}${input('seed','Seed',cfg.seed??4081,'number')}</div><div class="formgrid">
 ${select('start',T('Start / Filter','Start / filter'),{free:T('Freie Suche','Free search'),random:T('Zufall','Random'),paired:T('Paarmaximum','Pair maximum'),rotated:T('Orbitalrotation','Orbital rotation'),outside:T('Ungepaartes Spektrum','Unpaired spectrum')},cfg.start)}
 ${select('method',T('Methode','Method'),{projected:T('Projizierter Gradient','Projected gradient'),SLSQP:'SLSQP',compare:T('Beide vergleichen','Compare both')},cfg.method)}${input('runs',T('Starts','Starts'),cfg.runs||1,'number')}${input('steps',T('Schritte je Start','Steps per start'),cfg.steps||35,'number')}</div>
 <p>${T('Paarstart, Rotation und Spektralfilter benötigen d = 10. Das Filterkriterium prüft benachbarte Besetzungen mit Toleranz 10⁻⁷.','Paired starts, rotations and the spectral filter require d = 10. The filter compares adjacent occupations with tolerance 10⁻⁷.')}</p>
 <div class="inline"><button class="primary" id="search">${icon(6)} ${T('Suche starten','Run search')}</button><button id="stop">${T('Abbrechen','Cancel')}</button></div></section><div id="progress" class="stack"></div>`
}
function progress(){
 if(!$('#progress'))return
 const active=job?.state==='running'
 $('#search').disabled=active;$('#stop').disabled=!active
 if(!job)return
 $('#progress').innerHTML=`<section class="box stack"><div class="row"><h2>${esc(job.state)} · ${esc(job.method)}</h2><span class="num">${job.step} / ${job.total}</span></div><div class="bar"><i style="width:${100*job.step/job.total}%"></i></div><div class="row num"><span>p₁ = ${fmt(job.p1,9)}</span><span>p₂ = ${fmt(job.p2,9)}</span><span>${fmt(job.seconds,2)} s · ${fmt(job.peak_mib,1)} MiB peak</span></div>${job.error?'<p class="bad">'+esc(job.error)+'</p>':''}${job.results?.length?'<button id="all">'+icon(9)+T('Alle Endvektoren speichern','Save all final vectors')+' · JSON</button>':''}</section>`+(job.results||[]).map((v,i)=>`<section class="box stack"><div class="row"><h2>${v.method} · ${v.start+1}</h2>${badge('RESEARCH')}</div><div class="num">p₂ = ${v.p2_70}<br>p₁ = ${v.p1_70}<br>Δp₁ = ${v.residual}</div>
 <p>${esc(v.stop)} · ${T('Exakt am Ziel','Exact target')} ${v.on_slice?'✓':'×'} · ${T('Spektralabweichung','Spectral mismatch')} ${fmt(v.paired_spectrum_mismatch,9)} · ${v.retained?T('Filter erfüllt','Retained'):T('Filter verfehlt','Filtered out')}</p>
 <div class="inline"><button data-use="${i}">${T('Vektor prüfen','Validate vector')}</button><button data-lean="${i}">${icon(9)} Lean</button></div></section>`).join('')
}
async function poll(key){
 job=await api('lab/'+key)
 progress()
 if(job.state==='running')setTimeout(()=>poll(key),260)
}
function read(id){return $('#'+id).value.trim()}
function matrix(s,vector=false){
 if(s[0]==='['||s[0]==='{')return JSON.parse(s)
 const rows=s.split(/\n/).map(x=>x.trim().split(/[,\s;]+/))
 return vector?rows.flat():rows
}
function form(){
 const d=+read('d')
 if(page===1){
 const z=matrix(read('amp'),true)
 return Array.isArray(z)?{kind:read('kind'),d,normalize:$('#normalize').checked,amplitudes:z}:z
 }
 let pure=$('#pure').checked
 if(page===2){
 const data={kind:'density',d,pure,trace1:+read('trace1'),trace2:+read('trace2'),ordered:$('#ordered').checked}
 for(let k of ['gamma1','gamma2'])if(read(k))data[k]=matrix(read(k))
 return data
 }
 return {kind:'measure',N:+read('N'),d,pure,field:read('field'),p1:read('p1'),p2:read('p2'),u1:read('u1'),u2:read('u2'),occupations:read('occ')?matrix(read('occ'),true):null}
}
function wire(){
 pfWire()
 if($('#d')&&page===1)$('#kind').onchange=()=>{if(read('kind')==='pairs')$('#d').value=10}

 if($('#filter'))$('#filter').onchange=e=>{filter=e.target.value;e.target.closest('section').outerHTML=checks();wire()}
 if($('#plot')){
 const svg=$('#plot'),o=$('.plot output')
 svg.onpointermove=e=>{
 const a=new DOMPoint(e.clientX,e.clientY).matrixTransform(svg.getScreenCTM().inverse())
 const p=.1+(a.x-54)/3300,q=.02+(259-a.y)/1420
 o.hidden=p<.1||p>.25||q<.02||q>.19
 o.textContent='p₁ '+fmt(p,5)+'    p₂ '+fmt(q,5)+'\n'+T('Grenze','Bound')+' '+(p>=low[r.d]?fmt(ceiling(p,r.d),6):'—')
 o.style.left=a.x<300?'45%':'4%';o.style.top='12%'
 }
 svg.onpointerleave=()=>o.hidden=true
 }
 if($('#find')){
 $('#find').oninput=$('#proof').onchange=()=>{
 let n=0
 for(let el of $$('details[data-id]')){
 const t=info.rules[el.dataset.id]
 el.hidden=Boolean(read('proof')&&read('proof')!==t.status)||!JSON.stringify(t).toLowerCase().includes(read('find').toLowerCase())
 if(!el.hidden)n++
 }
 $('#found').textContent=String(n)
 }
 }
 for(const el of $$('.upload'))el.onchange=async()=>{
 const f=el.files[0];if(!f)return
 if(f.size>4000000)throw Error('4 MB max')
 const target=page===1?read('kind'):page===3?'measure':'gamma'+el.id.slice(-1)
 const obj=await api('import?target='+target+'&name='+encodeURIComponent(f.name),f)
 if(obj.d!=null||obj.kind==='measure'||obj.N!=null){await load(obj,'',page===3?3:0);return}
 if(page===1){
 if(!obj.amplitudes)throw Error(T('Amplituden erwartet','Expected amplitudes'))
 $('#amp').value=JSON.stringify(obj.normalize!=null?obj:obj.amplitudes)
 }
 if(page===2)for(const k of ['gamma1','gamma2'])if(obj[k])$('#'+k).value=JSON.stringify(obj[k])
 }
 progress()
}
document.addEventListener('click',async e=>{
 const b=e.target.closest('button,a'),id=b?.id
 if(id==='menu'){document.body.classList.toggle('open');return}
 if(document.body.classList.contains('open')&&!e.target.closest('aside')){document.body.classList.remove('open');return}
 if(!b)return
 const d=b.dataset
 if(d.pf){pfSelect(d.pf);render();return pfCompute()}
 if(id==='pfRun')return pfCompute()
 if(id==='pfSave'&&pfReport)return download(new Blob([JSON.stringify(pfReport,null,2)],{type:'application/json'}),'MQV-Pfaffian.json')
 if(id==='phaseLoad'){await load(info.examples.phases,'phases',4);$('#phaseBox').scrollIntoView();return}
 if(d.go!=null)return go(+d.go)
 if(d.rule){e.preventDefault();go(5);const el=$('details[data-id="'+d.rule+'"]');el.open=true;el.scrollIntoView({block:'center'});return}
 if(d.lang){
 const values=$$('article input,article textarea,article select').filter(a=>a.id&&a.type!=='file').map(a=>[a.id,a.value,a.checked])
 lang=localStorage.lang=d.lang;render()
 for(const [key,value,checked] of values){const el=document.getElementById(key);if(el){el.value=value;el.checked=checked}}
 if($('#find'))$('#find').oninput()
 }
 if(id==='theme'){light=!light;localStorage.theme=light?'light':'dark';document.documentElement.classList.toggle('light',light);b.innerHTML=icon(light?12:11)}
 if(d.example)await load(info.examples[d.example],d.example)
 if(id==='run')await load(form(),'',page===3?3:0)
 if(id==='compare'){
 const get=k=>read(k)==='active'?r.inputs:info.examples[read(k)]
 const z=await api('compare',{left:get('left'),right:get('right')})
 $('#differences').innerHTML=`<div class="num">‖Δγ₁‖ = ${fmt(z.gamma1,10)} &nbsp; ‖Δγ₂‖ = ${fmt(z.gamma2,10)}<br>p₂(A) = ${fmt(z.p2[0],9)} &nbsp; p₂(B) = ${fmt(z.p2[1],9)}</div>`
 }
 if(d.report)download(await api('report/'+d.report,r.inputs,true),'MQV-report.'+d.report)
 if(id==='search'){
 b.disabled=true
 const cfg=Object.fromEntries(['steps','runs','seed','d','target','field','method','start'].map(k=>[k,['steps','runs','seed','d'].includes(k)?+read(k):read(k)]))
 try{const j=await api('lab',cfg);await poll(j.id)}catch(err){b.disabled=false;throw err}
 }
 if(id==='stop'&&job)await api('lab/'+job.id,undefined,false,'DELETE')
 if(id==='all')download(new Blob([JSON.stringify(job,null,2)],{type:'application/json'}),'MQV-search.json')
 if(d.use!=null)await load(job.results[+d.use].state,'',0)
 if(d.lean!=null)download(await api('lean-vector',job.results[+d.lean].state,true),'Candidate.lean')
})
document.addEventListener('keydown',e=>{if(e.key==='Escape')document.body.classList.remove('open')})
async function init(){info=await api('info');await load(info.examples.extremal,'extremal')}
init()
