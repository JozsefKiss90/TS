import * as k from '../../../.opencode/skills/anatomy/kit/iso-kit.mjs'

// A two-place document scanner reads the claims together. A separate comparator
// checks their order against the job before the call counter can advance.
// Chassis: four feet, sill, shell, lip, deck, four fasteners and slots.
// Platen: recess, two wells, index cards, retaining clips, twin tracks with
// end stops and inserts. Head: shoes, bridge, scan slit, cap, grip and vents.
// Register: housing, bezel, glass, counter, two status lenses, connector grille.
export function machine(){
  const P=k.fitProjection(k.boxCorners({x:0,y:0,w:620,d:300},0,75),840,460,
    {azimuth:72,elevation:47,pad:13})
  const offset=(x,y)=>k.iso([x,y,0],P).map((v,i)=>v-P.origin[i])
  const plane=(x,y,z,body)=>`<g transform="matrix(${[...offset(1,0),...offset(0,1),...k.iso([x,y,z],P)] .join(' ')})">${body}</g>`
  let out=''
  function part(x,y,z,w,d,h,color='',r=3){
    const shape=k.slabOf({x,y,w,d,r:Math.min(r,w/2,d/2)},z,h,P,5,Math.min(.8,h/3))
    out+=`<g style="--anatomy-top:${color||'#455852'}">${k.solidSvg(shape,{tone:'mid'})}</g>`
  }
  const metal='#98a69e',dark='#132d29',ivory='#dddcd0',brass='#efac56'
  for(const x of [18,550])for(const y of [16,246])part(x,y,0,52,38,10,dark)
  part(0,0,10,620,300,12,dark,15)
  part(0,0,22,620,300,16,'#63746c',15)
  part(4,4,38,612,292,3,metal,12)
  part(8,8,41,604,284,2,'#314942',10)
  for(const x of [20,600])for(const y of [20,280]){
    part(x-5,y-5,43,10,10,2,metal,3)
    part(x-3,y-1,45,6,2,.4,dark)
  }
  part(42,19,43,354,262,3,dark,8)
  for(const x of [46,380]){
    part(x,24,46,12,252,4,metal)
    part(x+3,28,50,6,244,1,dark)
    for(const y of [24,262])part(x-1,y,51,14,14,6,ivory)
  }
  for(const i of [0,1]){
    const x=66+i*158
    out+=`<g id="bay${i}" class="bay" tabindex="0" role="button">`
    part(x,52,46,148,196,2,'#243b35')
    out+=plane(x+74,151,48,'<text text-anchor="middle" fill="#b9c9b9" font-size="13">NO MATCH</text>')
    out+='<g class="paper">'
    part(x+3,55,48,142,190,2,i?'#f3e7c7':'#d6ecdf',5)
    out+=plane(x+3,55,50,`<g fill="#203932">
      <text x="12" y="30" font-size="21" font-weight="bold" class="ident"></text>
      <text x="12" y="55" font-size="15" class="query"></text>
      <rect x="12" y="67" width="118" height="1"/>
      <text x="12" y="94" font-size="15" class="sources"></text>
      <g class="marks"></g>
      <text x="12" y="153" font-size="12" class="snapshot"></text>
      ${Array.from({length:10},(_,i)=>`<rect x="${11+12*i}" y="168" width="6" height="10" rx="1"/>`).join('')}
    </g>`)
    out+='</g>'
    for(const dx of [6,118])part(x+dx,242,48,24,8,4,metal)
    out+='</g>'
  }
  const move=y=>offset(0,y).map(n=>n+'px').join(',')
  out+=`<g id="head" pointer-events="none" style="--scan:${move(101)};--end:${move(213)}">`
  for(const x of [43,377])part(x,38,51,18,11,11,metal)
  part(42,38,62,354,11,7,brass)
  part(48,39,69,342,6,2,dark)
  part(55,41,71,328,2,1,'var(--signal)')
  part(183,36,71,72,16,5,metal)
  for(let i=0;i<9;i++)part(192+i*6,39,76,4,10,1,dark)
  out+='</g>'
  part(412,24,43,174,252,12,'#586e63',10)
  part(420,34,55,158,142,4,metal,7)
  part(425,39,59,148,132,2,'#0a241e',5)
  out+=plane(499,41,61,`<g text-anchor="middle" fill="var(--signal)">
    <text y="25" font-size="13">MODEL CALLS</text>
    <text y="87" id="digits" font-size="68">00</text>
    <text y="114" id="register" font-size="15"></text></g>`)
  for(const [i,t] of ['PACK','JOB'].entries()){
    const x=427+i*74
    part(x,187,55,67,37,3,dark)
    part(x+5,192,58,57,6,1,`var(--led${i})`)
    out+=plane(x+33,216,58,`<text fill="#efefe6" text-anchor="middle" font-size="13">${t}</text>`)
  }
  for(let i=0;i<13;i++)part(432+i*11,237,55,6,26,1,dark)
  return out
}
