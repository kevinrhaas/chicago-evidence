const n=52;console.log(JSON.stringify(Object.fromEntries(Array.from({length:n},(_,i)=>{
const t=2*Math.PI*i/n;const b=Math.max(0,Math.min(1,(i-22)/2,(31-i)/5));
return ["f"+String(i).padStart(2,"0"),{az:-.32-.8*Math.cos(t),el:.23+.12*Math.sin(t),yaw:.14*Math.sin(t),b:b*b*(3-2*b)}]}))));
