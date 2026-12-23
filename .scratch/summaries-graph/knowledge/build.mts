// Run with hermes-sdk-lab/node_modules/.bin/tsx .scratch/summaries-graph/knowledge/build.mts
import {readFileSync,writeFileSync} from 'node:fs'
import assert from 'node:assert/strict'
import {JsonExportAdapter,loadExport} from '../../../hermes-sdk-lab/10-graph-evidence/src/export-adapter.ts'
import {assembleContextPack,packForDispatch} from '../../../hermes-sdk-lab/11-evidence-in-the-loop/src/context-pack.ts'
import {admitTaskSpec} from '../../../hermes-sdk-lab/07-tool-loop/src/task-spec.ts'
import {runTask} from '../../../hermes-sdk-lab/07-tool-loop/src/supervisor.ts'
import {FakeModelGateway} from '../../../hermes-sdk-lab/07-tool-loop/src/fake-gateway.ts'
import {machine} from './machine.mjs'

const url=(name:string)=>new URL(name,import.meta.url)
const read=(name:string)=>readFileSync(url(name),'utf8')
const lab='../../../hermes-sdk-lab/'
const graph=loadExport(url(lab+'10-graph-evidence/data/graph-export.json'))
const port=new JsonExportAdapter(graph,()=>graph.exported_at)
const job=admitTaskSpec(JSON.parse(read(lab+'11-evidence-in-the-loop/specs/audit-atlas-grounded.json')))
if(!job.admitted)throw Error(job.rejections.join('\n'))
const {spec}=job
const scenarios=[
  ['intact','Both answers','The graph returns a supervisor record and a trace record.'],
  ['partial','Trace missing','The trace search returns an empty row. The supervisor record still has two sources.'],
  ['empty','No matches','Neither query finds an item. Both searches still have a row.'],
  ['weak','One source removed','The supervisor claim still says “confirmed” after losing its second source.'],
  ['mixed','Mixed snapshots','The trace answer now comes from a different graph snapshot.'],
  ['order','Reversed questions','A different job assembled the same records in reverse query order.']
]
async function experiment([key,label,hint]:string[],write:boolean){
  const rows=[]
  const queries=[...spec.evidenceQueries]
  if(key==='order')queries.reverse()
  const admission=await assembleContextPack({async search(q,limit){
    const b=structuredClone(await port.search(q,limit))
    if(key==='empty'||key==='partial'&&q==='trace')b.items=[]
    if(key==='weak'&&q==='supervisor')b.items[0].provenance.sources.length=1
    if(key==='mixed'&&q==='trace')b.assembledBy.snapshot='alternate-snapshot'
    rows.push({q,snapshot:b.assembledBy.snapshot,items:b.items})
    return b
  }},{...spec,evidenceQueries:queries})
  const pack=admission.admitted?packForDispatch(admission.pack):undefined
  const name=write?'graph_writeback':'graph_health'
  const input=write?{graph:'atlas',patch:'drop orphans'}:{graph:'atlas'}
  const usage={inputTokens:1,outputTokens:1} // fake usage, never presented as measured cost
  const gateway=new FakeModelGateway([
    {ok:true,reply:{text:'',stop:'wants_tool',usage,requestId:null,calls:[{id:'proposal',name,input}]}},
    {ok:true,reply:{text:'Acknowledged.',stop:'completed',usage,requestId:null,calls:[]}}
  ])
  const events=[]
  const report=await runTask(gateway,spec,{pack,trace:{append({at,...event}){events.push(event)}}})
  const turns=gateway.calls.map(c=>c.transcript)
  const passes=['intact','partial'].includes(key)
  assert.equal(report.modelCalls,passes?2:0)
  assert.equal(turns.length,report.modelCalls)
  assert.equal(admission.admitted,passes||key==='order')
  assert.equal(report.evidenceIds.length,passes?key==='partial'?1:2:0)
  if(passes)assert.equal(turns[1].at(-1).results[0].failed,write)
  else assert.equal(report.outcome,'no_evidence')
  return {key,label,hint,name,rows,pack,error:admission.admitted?null:admission.rejections.join('\n'),
    outcome:report.outcome,reason:report.notes[0],ids:report.evidenceIds,turns,events}
}
const runs=await Promise.all(scenarios.flatMap(s=>[experiment(s,false),experiment(s,true)]))
const skill='../../../.opencode/skills/anatomy/'
const html=read('page.html').replace('/*kit*/',()=>read(skill+'kit/iso.css'))
  .replace('<!--reader-->',()=>machine())
  .replace('/*runs*/',()=>`const runs=${JSON.stringify(runs).replaceAll('<','\\u003c')}`)
writeFileSync(url('../knowledge-machine.html'),html+`<!--${read(skill+'LICENSE')}-->`)
console.log(`${runs.length} lab paths verified and embedded`)
