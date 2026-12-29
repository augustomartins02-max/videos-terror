// node render.js port f0 f1 : writes fr/NNNNN.jpg
const fs=require('fs');const[,,port,a,b]=process.argv;
require('./run.js')('film.html',+port).then(async({p,close})=>{let s=Date.now();for(let i=+a;i<+b;i++){const o=`fr/${String(i).padStart(5,'0')}.jpg`;if(fs.existsSync(o))continue;const u=await p.evaluate(t=>frame(t,.95),i/30);fs.writeFileSync(o,Buffer.from(u.split(',')[1],'base64'));if(i%100==0)console.log(i,((Date.now()-s)/1000).toFixed(0))}await close();console.log('DONE',a,b)}).catch(e=>{console.log('ERR',e.message);process.exit(1)})
