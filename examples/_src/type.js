// 按墨迹左边缘对齐：<b data-x="80"> 里每个字真正的左边落在 80
document.fonts.ready.then(()=>{const c=document.createElement('canvas').getContext('2d');
for(const e of document.querySelectorAll('[data-x]')){const s=getComputedStyle(e);c.font=`${s.fontWeight} ${s.fontSize} ${s.fontFamily}`;
const t=e.innerHTML.split('<br>')[0].replace(/<[^>]+>/g,'');e.style.left=(+e.dataset.x+c.measureText(t).actualBoundingBoxLeft)+'px'}
// 像素字：先在小画布上画，再整数倍放大
for(const e of document.querySelectorAll('[data-px]')){const [n,k]=e.dataset.px.split(',').map(Number),L=e.innerHTML.split('<br>');const v=document.createElement('canvas');const x=v.getContext('2d');const f=`500 ${n}px "PingFang SC"`;x.font=f;
v.width=Math.ceil(Math.max(...L.map(l=>x.measureText(l).width)))+2;const h=Math.round(n*(k>2?1.2:1.36));v.height=h*L.length;x.font=f;x.textBaseline='alphabetic';x.fillStyle='#000';L.forEach((l,i)=>x.fillText(l,1,h*i+Math.round(n*(k>2?.92:.98))));
const d=x.getImageData(0,0,v.width,v.height),m=getComputedStyle(e).color.match(/\d+/g).map(Number);for(let i=0;i<d.data.length;i+=4){const a=d.data[i+3]>104;d.data.set([...m.slice(0,3),a?255:0],i)}x.putImageData(d,0,0);
v.style.cssText=`position:static;width:${v.width*k}px;height:${v.height*k}px;image-rendering:pixelated;display:block`;e.replaceChildren(v)}});
