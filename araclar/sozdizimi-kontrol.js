const fs=require('fs'); const s=fs.readFileSync(process.argv[2],'utf8');
const re=/<script(?![^>]*src)[^>]*>([\s\S]*?)<\/script>/g; let m,bad=0;
while((m=re.exec(s))){ try{ new Function(m[1]); }catch(e){ bad++; console.log(e.message); } } console.log('bad',bad);
const keys={}; const r2=/^\s*(['"])((?:(?!\1)[^\\]|\\.)+)\1:\{en:/gm; let k; while((k=r2.exec(s))){ keys[k[2]]=(keys[k[2]]||0)+1; }
console.log('keys', Object.keys(keys).length, 'dup', Object.entries(keys).filter(([a,b])=>b>1));
