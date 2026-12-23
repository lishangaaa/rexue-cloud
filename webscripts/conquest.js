const H={u8:v=>(v&255).toString(16).padStart(2,'0'),u16:v=>H.u8(v>>8)+H.u8(v),u32:v=>H.u16(v>>>16)+H.u16(v),u64:v=>{let x=BigInt(v);return H.u32(Number((x>>32n)&0xffffffffn))+H.u32(Number(x&0xffffffffn));}};
const U=api.uid?api.uid():0;
const call=(p,args,ms)=>{const r=api.call(p,args||'',ms||8000);if(!r.ok){api.err('请求失败: '+r.err);return null;}return new Uint8Array(r.hex.length/2).map((_,i)=>parseInt(r.hex.substr(i*2,2),16));};
const DV=b=>new DataView(b.buffer,b.byteOffset,b.byteLength);
const u16=(dv,o)=>dv.getUint16(o),u32=(dv,o)=>dv.getUint32(o),u64=(dv,o)=>BigInt(dv.getUint32(o))*4294967296n+BigInt(dv.getUint32(o+4));
const res=(p,c)=>api.result?api.result(p,c):{ok:c===1,text:c===1?'成功':'返回码 '+c};

// 征服之岛信息 21505（同 14807 结构）
const b=call(21505);if(!b)return;
const dv=DV(b);
api.ok('海洋占点: 次数 '+u16(dv,0)+'，已用 '+u16(dv,2)+'，可买 '+u16(dv,4)+'，飞机等级 '+u16(dv,6));
let o=10,n=u16(dv,8);let list=[];for(let i=0;i<n;i++){list.push(u32(dv,o));o+=4;}
if(o+4<=b.length)api.log('列表 '+JSON.stringify(list)+'，胜利气体 '+u32(dv,o));

