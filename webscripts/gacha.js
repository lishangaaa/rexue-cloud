const H={u8:v=>(v&255).toString(16).padStart(2,'0'),u16:v=>H.u8(v>>8)+H.u8(v),u32:v=>H.u16(v>>>16)+H.u16(v),u64:v=>{let x=BigInt(v);return H.u32(Number((x>>32n)&0xffffffffn))+H.u32(Number(x&0xffffffffn));}};
const U=api.uid?api.uid():0;
const call=(p,args,ms)=>{const r=api.call(p,args||'',ms||8000);if(!r.ok){api.err('请求失败: '+r.err);return null;}return new Uint8Array(r.hex.length/2).map((_,i)=>parseInt(r.hex.substr(i*2,2),16));};
const DV=b=>new DataView(b.buffer,b.byteOffset,b.byteLength);
const u16=(dv,o)=>dv.getUint16(o),u32=(dv,o)=>dv.getUint32(o),u64=(dv,o)=>BigInt(dv.getUint32(o))*4294967296n+BigInt(dv.getUint32(o+4));
const res=(p,c)=>api.result?api.result(p,c):{ok:c===1,text:c===1?'成功':'返回码 '+c};

// 召唤商店刷新时间 12020：3 商店 × 3×u32
const b=call(12020);if(!b)return;
const dv=DV(b);
for(let i=0;i<3;i++)api.log('商店'+(i+1)+' 刷新: '+u32(dv,i*12)+' / '+u32(dv,i*12+4)+' / '+u32(dv,i*12+8));
api.log('卡池: 24001 精灵 / 24002 装备 / 24100 神装（12003 draw_type=2 钻石十连）');

