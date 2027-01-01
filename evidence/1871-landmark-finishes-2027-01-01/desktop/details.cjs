const fs=require('node:fs'), assert=require('node:assert/strict');
const f=process.argv[2]||__dirname+'/log.json';
const s=JSON.parse(fs.readFileSync(f)).reads;
for(const [name,r] of Object.entries(s)){
 const rows=r.batches;const q=test=>rows.filter(test).reduce((n,b)=>n+b.triangles,0);
 assert.equal(r.triangles,q(()=>true));assert.equal(r.calls,rows.reduce((n,b)=>n+b.calls,0));
 const projected=rows.filter(b=>b.interior).reduce((n,b)=>n+(b.generated?b.triangles*b.intersecting/b.count:b.triangles),0);
 const detail={name,projected,frame:r.triangles,interior:q(b=>b.interior),generated:q(b=>b.generated),rest:q(b=>!b.interior),largest:rows.slice().sort((a,b)=>b.triangles-a.triangles).slice(0,6).map(b=>[b.model||b.mesh,b.count,b.triangles,b.intersecting])};console.log(JSON.stringify(detail));
}
