"use strict"

function globalWindow(){
 const w=r.global_window
 if(!w){
  if(r.checks.find(t=>t.id==='global')?.status!=='INCONCLUSIVE')return ''
  return `<p class="notice">${T('Die globale Grenze erfordert exakt p₁ = 7/54. Ein gerundeter Wert oder ein Messintervall reicht hier nicht.','The global bound requires exactly p₁ = 7/54. A rounded value or uncertainty interval is insufficient.')}</p>`
 }
 const explanation={
  FAIL:T('Das gesamte Messintervall liegt auf oder über der ausgeschlossenen Grenze.','The entire interval lies at or above the excluded endpoint.'),
  INCONCLUSIVE:T('Das Messintervall berührt oder überschreitet die Grenze.','The interval touches or crosses the boundary.'),
  PASS:T('89 ist im Paarmodell erreichbar. Ob ein allgemeiner Zustand mehr erreicht, bleibt offen.','A paired state attains 89. Whether a general state can exceed it remains open.')
 }
 return `<section class="box stack" id="globalWindow"><div class="row"><h2>${T('Bei exakt p₁ = 7/54','At exactly p₁ = 7/54')}</h2>${badge(w.status)}</div>
 <div class="row"><strong class="big gold">972 p₂ = ${fmt(w.score,7)}</strong><a data-rule="global" href="#bounds">${T('Strikte Grenze','Strict bound')} · 972 p₂ &lt; 90.69808</a></div>
 <p>${explanation[w.status]} ${T('Ein bestandener Test allein belegt keine Realisierbarkeit.','Passing this check alone does not establish feasibility.')}</p></section>`
}

function channelBox(){
 const c=r.channels
 if(!c)return ''
 return `<section class="box stack" id="channelLoss"><div class="row"><h2>${T('Verlust in 21 Kanälen','Loss across 21 channels')}</h2><a href="#bounds" data-rule="cauchy">K27.groups</a></div>
 <p>${T('Wir trennen die Amplituden danach, ob sie eine gerade oder ungerade Zahl der Orbitale 0 bis 3 belegen. Die 210 Quadrate messen, wie weit die beiden Keilquadrate von linearer Abhängigkeit entfernt sind. Bei Abhängigkeit ist die Summe null.','Split amplitudes by even or odd occupation of orbitals 0 to 3. The 210 squares measure the failure of the two exterior squares to be linearly dependent. For dependent vectors the sum is zero.')}</p>
 <div class="scroll"><table><thead><tr><th>${T('Beiträge','Terms')}</th><th>${T('Quadrate','Squares')}</th><th>${T('Summe','Sum')}</th></tr></thead><tbody>
 ${['2 × 2','4 × 4','2 × 4'].map((name,i)=>`<tr><td>${name}</td><td>${c.counts[i]}</td><td class="num">${c.squares[i].toPrecision(6)}</td></tr>`).join('')}</tbody></table></div>
 <div class="row"><strong>D = ${c.squares.reduce((x,y)=>x+y,0).toPrecision(7)}</strong><small>${T('Untergrenze für 2 × 4','Lower bound for 2 × 4')} · ${c.lower.toPrecision(6)}</small></div></section>`
}

function phaseBox(){
 const c=r.pair?.cut_phases
 const title=T('Zwei Drehungen, eine Wirkung','Two rotations, one effect')
 return `<section class="box stack" id="phaseBox"><div class="row"><h2>${title}</h2><button id="phaseLoad">${T('Phasenbeispiel laden','Load phase example')}</button></div>
 <p>${T('Jede Drehung ändert die Phase aller Amplituden mit gerader Belegung der vier ausgewählten Orbitale. Bei Paarzuständen bleibt die Einteilchenmatrix dabei gleich.','Each rotation changes the phase of every amplitude with even occupation of the four selected orbitals. This preserves the one-body matrix of a paired state.')}</p>
 ${c?`<div class="scroll"><table><thead><tr><th>${T('Schnitt','Cut')}</th><th>972 p₂</th><th>Δ</th></tr></thead><tbody>
 ${[[T('Ausgangswert','Start'),c.start],['0456 · +π/2',c.first],['2458 · −π/2',c.second],[T('Gemeinsam','Together'),c.joint]].map(([label,v])=>`<tr><td>${label}</td><td class="num">${fmt(v)}</td><td class="num">${fmt(v-c.start)}</td></tr>`).join('')}</tbody></table></div>
 <p>${T('Bester der 210 Einzelschnitte bei +π/2','Best of 210 single cuts at +π/2')} · ${fmt(c.best_single)} · ${c.unchanged} ${T('unverändert','unchanged')}</p>`:''}
 <small>${T('Die Tabelle rechnet numerisch für die geladenen Paare. Der Lean-Satz für alle Einzelwinkel gilt für das exakte Beispiel mit √(197/13).','The table evaluates the loaded pairs numerically. The Lean statement for all single angles concerns the exact example with √(197/13).')} <a href="#bounds" data-rule="jointPhase">KPair.example27</a></small></section>`
}

let pfDraft, pfReport, pfPreset='arc', pfSerial=0
function pfSelect(name){
 const data=name==='sector'?r.sector_matrix:info.pfaffian[name]
 if(!data)return
 const compact=m=>'['+m.map(row=>JSON.stringify(row)).join(',\n ')+']'
 pfDraft={F:compact(data.F),D:compact(data.D),normalize:data.normalize,target:String(100*data.target),mass:data.mass}
 pfPreset=name
 pfReport=null
 pfSerial++
}
const pfNum=x=>x==null?'—':Number(x.toPrecision(8)).toString()
function pfResult(){
 if(!pfReport)return `<p>${T('Berechne die eingegebenen Matrizen, um das Profil zu sehen.','Evaluate the current matrices to see the profile.')}</p>`
 const t=pfReport.result
 const status={
  LOW_NUMERICAL_RANK:T('Numerisch zu kleiner Rang. Bei exakt zu kleinem Rang ist der Pfaffian immer null.','Insufficient numerical rank. If the rank is truly deficient, the Pfaffian vanishes identically.'),
  ZERO_MAP:T('Diese Paarung ergibt immer null.','This pairing gives zero for every input.'),
  ZERO_OR_NEAR:T('Am Nullniveau gilt ein eigener Satz zur lokalen Steigung. Hier wird kein Gradient ausgewiesen.','A separate local slope theorem applies at zero. No gradient is reported here.'),
  INCONCLUSIVE:T('Rundungsfehler oder schlechte Kondition lassen keine sichere Auswertung zu.','Rounding or poor conditioning prevents a reliable evaluation.'),
  CONSISTENT:T('Der berechnete Gradient liegt innerhalb der numerischen Toleranz des Profils.','The computed gradient respects the profile within numerical tolerance.')
 }
 const metrics=[
  [T('Pfaffianbetrag','Pfaffian modulus'),pfNum(t.level)],
  [T('Höchstwert','Maximum level'),pfNum(t.maximum)],
  [T('Kleinster Winkel','Minimum angle'),t.min_angle==null?'—':pfNum(t.min_angle*180/Math.PI)+'°'],
  [T('Numerischer Rang von D','Numerical rank of D'),t.rank]
 ]
 const rows=[
  ['Pf(2 F D Fᵀ)',esc(t.pfaffian)],
  [T('Zielniveau','Target level'),pfNum(t.maximum==null?null:t.target*t.maximum)],
  [T('Gradientenquadrat','Squared gradient'),pfNum(t.gradient_sq)],
  [T('Obergrenze am selben Niveau','Upper bound at this level'),pfNum(t.gradient_cap_sq)],
  [T('Maximale Steigung bei null','Maximum slope at zero'),pfNum(t.zero_slope_max)],
  [T('Restfehler Pf² = det','Residual for Pf² = det'),pfNum(t.determinant_residual)],
  [T('Lineare Koordinaten zur Nullerkennung','Linear coordinates for zero detection'),t.detector_coordinates??'—']
 ]
 return `<div class="pf-metrics">${metrics.map(([k,v])=>`<div><small>${k}</small><strong>${v}</strong></div>`).join('')}</div>
 ${t.fraction==null?'':`<div class="pf-track" role="img" aria-label="${fmt(100*t.fraction,3)}%"><div style="width:${Math.min(100,100*t.fraction)}%"></div><i style="left:${100*t.target}%"></i></div><div class="row"><small>${T('Betrag','Level')} · ${fmt(100*t.fraction,2)} %</small><small class="gold">${T('Ziel','Target')} · ${fmt(100*t.target,2)} %</small></div>`}
 ${profileGraph(t)}<p>${status[t.status]}</p><p>${T('Der Winkel ist der kleinste Abstand zwischen den beiden Niveaus über alle normierten Matrizen. Die eingegebene Matrix muss diesen Abstand nicht erreichen.','The angle is the minimum distance between the two levels over all unit matrices. Your input need not attain this distance.')}</p>
 <div class="scroll"><table><tbody>${rows.map(([k,v])=>`<tr><td>${k}</td><td class="num">${v}</td></tr>`).join('')}</tbody></table></div>
 <small>${T('Die Nullerkennung bezieht sich auf lineare Messungen auf dem gesamten Matrizenraum. Alle Zahlen hier sind numerische Auswertungen.','Zero detection refers to linear observations on the whole matrix space. All numbers here are numerical evaluations.')}</small>
 <div class="inline"><button id="pfSave">${icon(9)} JSON</button><a data-rule="pfProfile" href="#bounds">FullPf.full_profile</a><a href="papers/05_Pfaffian_Profiles.pdf" target="_blank" rel="noopener">Paper V ↗</a></div>`
}
function pfPage(){
 if(!pfDraft)pfSelect('arc')
 const choices={arc:T('4 × 6 · Zwischenwert','4 × 6 · Interior'),top:T('Höchstwert','Maximum'),zero:T('Nullniveau','Zero level'),complex:T('Komplexe Phase','Complex phase'),low:T('Rangdefizit','Deficient rank')}
 if(r.sector_matrix)choices.sector=T('4 × 20 · Aus aktuellem Zustand','4 × 20 · Current state')
 return `<section class="box stack"><div class="row"><h2>${T('Wie nahe liegen zwei Pfaffian-Niveaus?','How close are two Pfaffian levels?')}</h2><span class="tag">|Pf(2 F D Fᵀ)|</span></div>
 <p>${T('F enthält die Zeilenvektoren. Die schiefsymmetrische Matrix D legt fest, welche Spalten sich paaren. Wähle das Nullniveau und das Ziel 100 %, um den kürzesten Weg zum Maximum zu sehen.','F contains the row vectors. The skew-symmetric matrix D specifies how columns pair. Choose the zero example and a 100% target to see the shortest path to the top level.')}</p>
 <div class="inline">${Object.entries(choices).map(([k,name])=>`<button data-pf="${k}" aria-pressed="${k===pfPreset}">${name}</button>`).join('')}</div>
 ${r.sector_matrix?'':`<small>${T('Für die 4 × 20-Übernahme lade im Dashboard eine zufällige Vierform mit zehn Orbitalen. Im Paarbeispiel ist dieser Sektor leer.','To import a 4 × 20 matrix, load a random ten-orbital four-form in the dashboard. The paired example has an empty sector.')}</small>`}
 ${pfPreset==='sector'?`<small>${T('Sektormasse vor Normierung','Sector mass before normalization')} · ${pfNum(pfDraft.mass)}</small>`:''}</section>
 <div class="grid"><section class="box stack"><h2>${T('Eingaben','Inputs')}</h2><label>F · ${T('Gerade Zeilenzahl von 2 bis 10','Even row count from 2 to 10')}<textarea id="pfF" spellcheck="false">${esc(pfDraft.F)}</textarea></label>
 <label>D · Dᵀ = −D<textarea id="pfD" spellcheck="false">${esc(pfDraft.D)}</textarea></label>
 <small>${T('Bis 32 Spalten. JSON oder eine Zeile pro Vektor. Komplexe Werte wie "1+2j".','Up to 32 columns. JSON or one row per vector. Complex entries such as "1+2j".')}</small>
 ${toggle('pfNorm',T('F auf Frobeniusnorm 1 normieren','Normalize F to unit Frobenius norm'),pfDraft.normalize)}
 <label>${T('Ziel in % des Maximums','Target as % of maximum')}<input type="number" min="0" max="100" step="any" id="pfTarget" value="${esc(pfDraft.target)}"></label>
 <button class="primary" id="pfRun">${T('Profil berechnen','Compute profile')}</button></section>
 <section class="box stack"><div class="row"><h2>${T('Ergebnis','Result')}</h2><span class="tag">${T('Numerisch','Numerical')}</span></div><div class="stack" id="pfResult" aria-live="polite">${pfResult()}</div></section></div>`
}
function pfWire(){
 if(!$('#pfRun'))return
 for(const el of $$('#pfF,#pfD,#pfTarget,#pfNorm'))el.oninput=()=>{
  pfSerial++;pfPreset='';pfReport=null
  pfDraft={F:read('pfF'),D:read('pfD'),normalize:$('#pfNorm').checked,target:read('pfTarget')}
  $$('[data-pf]').forEach(b=>b.setAttribute('aria-pressed','false'))
  $('#pfResult').innerHTML=pfResult()
 }
}
async function pfCompute(){
 const mark=++pfSerial
 if(!read('pfTarget'))throw Error(T('Bitte ein Ziel eingeben.','Enter a target.'))
 const data={F:matrix(read('pfF')),D:matrix(read('pfD')),normalize:$('#pfNorm').checked,target:Number(read('pfTarget'))/100}
 const res=await api('pfaffian',data)
 if(mark!==pfSerial)return
 pfReport=res
 if($('#pfResult'))$('#pfResult').innerHTML=pfResult()
}

// Both axes use fractions of their respective maxima. The zero endpoint is a slope.
function profileGraph(t){
 if(t.fraction==null||t.status==='INCONCLUSIVE')return ''
 const n=t.shape[0],x=v=>44+354*v,y=v=>135-116*v
 const path=Array.from({length:121},(_,i)=>{
  const u=(i/120)**2/n
  const p=Math.sqrt(n*u*((1-u)/(1-1/n))**(n-1))
  const slope=(1-u)**((n-2)/2)*(1-n*u)
  return `${i?'L':'M'}${x(p).toFixed(2)},${y(slope).toFixed(2)}`
 }).join(' ')
 const caption=T('Maximale Steigung je Niveau','Maximum slope at each level')
 return `<figure class="pf-graph"><figcaption>${caption}</figcaption>
 <svg viewBox="0 0 418 162" role="img" aria-label="${caption}">
 <g fill="none" stroke="var(--line)"><path d="M44 19V135H398"/><path stroke-dasharray="3 4" d="M44 19H398 M44 77H398 M221 19V135 M398 19V135"/></g>
 <path d="${path}" fill="none" stroke="var(--teal)" stroke-width="2.6"/>
 <path d="M${x(t.target)} 12V135" stroke="var(--gold)" stroke-width="1.5" stroke-dasharray="5 4"/>
 <circle cx="44" cy="19" r="3" stroke="var(--teal)" fill="var(--panel)"/>
 ${t.gradient_sq==null?'':`<circle cx="${x(t.fraction)}" cy="${y(Math.sqrt(t.gradient_sq)/t.zero_slope_max)}" r="5" stroke="var(--panel)" stroke-width="2" fill="var(--fg)"/>`}
 <g fill="var(--dim)" font-size="11"><text x="0" y="23">100%</text><text x="7" y="81">50%</text><text x="24" y="138">0</text>
 <text x="44" y="153">0</text><text text-anchor="middle" x="221" y="153">${T('Niveau','Level')} · 50%</text><text text-anchor="end" x="398" y="153">100%</text></g></svg>
 <small>${T('Beide Achsen sind auf ihren Höchstwert bezogen. Gold markiert das Ziel.','Both axes are relative to their maxima. Gold marks the target.')} ${t.gradient_sq==null?T('Der offene Kreis kennzeichnet die maximale Steigung bei null.','The open circle denotes the maximum slope at zero.'):T('Der Punkt zeigt die Gradientenlänge deiner Matrix.','The dot shows the gradient norm of your matrix.')}</small></figure>`
}
