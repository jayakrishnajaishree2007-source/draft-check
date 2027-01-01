// node tests/test_relay.mjs
import assert from 'node:assert';
import fs from 'node:fs';
fs.writeFileSync('/tmp/worker.mjs',fs.readFileSync(new URL('../relay/worker.js',import.meta.url)));
const w=(await import('/tmp/worker.mjs')).default,S='https://jayakrishnajaishree2007-source.github.io';let calls=[];
globalThis.fetch=async(u,o)=>{assert.equal(u,'https://api.infini-gram.io/');const b=JSON.parse(o.body);calls.push(b);
  if(b.query.includes('broken'))return Response.json({error:'x'},{status:500});
  if(b.query_type==='find')return Response.json(b.query.includes('common')?{cnt:9000,segment_by_shard:[[0,9000]]}:b.query.includes('copied')?{cnt:2,segment_by_shard:[[5,5],[7,9]]}:{cnt:0,segment_by_shard:[[1,1]]});
  assert.equal(b.s,1);assert.equal(b.rank,7);
  return Response.json({metadata:JSON.stringify(b.query.includes('paper')?{path:'pes2o/x.gz',metadata:{id:'12345'}}:{path:'dclm',metadata:{id:'https://a.org/x',metadata:{url:'https://a.org/x'}}})})};
const go=(q,h={origin:S},m='POST')=>w.fetch(new Request('https://r.dev/',{method:m,headers:h,body:m==='POST'?JSON.stringify({q}):undefined}));
let r=await go(['a copied phrase here','a copied paper phrase','an original phrase','a common phrase','a broken phrase','this AND that here']);
assert.equal(r.headers.get('access-control-allow-origin'),S);
assert.deepEqual((await r.json()).r,[{n:2,s:['https://a.org/x']},{n:2,s:['https://api.semanticscholar.org/CorpusID:12345']},{n:0,s:[]},{n:9000,s:[]},{n:-1,s:[]},{n:0,s:[]}]);
assert(calls.some(c=>c.query==='this and that here'));
assert.equal((await go(['a copied phrase'],{origin:'https://evil.example'})).status,403);assert.equal((await go(['a copied phrase'],{})).status,403);
assert.equal((await go(Array(21).fill('long enough'))).status,400);assert.equal((await go(['x'.repeat(301)])).status,400);assert.equal((await go(null,{origin:S},'OPTIONS')).status,204);
let last;for(let i=0;i<61;i++)last=await go(['an original phrase']);assert.equal(last.status,429);console.log('relay ok');
