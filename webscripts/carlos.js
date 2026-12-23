const H={u8:v=>(v&255).toString(16).padStart(2,'0'),u16:v=>H.u8(v>>8)+H.u8(v),u32:v=>H.u16(v>>>16)+H.u16(v),u64:v=>{let x=BigInt(v);return H.u32(Number((x>>32n)&0xffffffffn))+H.u32(Number(x&0xffffffffn));}};
const U=api.uid?api.uid():0;
const call=(p,args,ms)=>{const r=api.call(p,args||'',ms||8000);if(!r.ok){api.err('请求失败: '+r.err);return null;}return new Uint8Array(r.hex.length/2).map((_,i)=>parseInt(r.hex.substr(i*2,2),16));};
const DV=b=>new DataView(b.buffer,b.byteOffset,b.byteLength);
const u16=(dv,o)=>dv.getUint16(o),u32=(dv,o)=>dv.getUint32(o),u64=(dv,o)=>BigInt(dv.getUint32(o))*4294967296n+BigInt(dv.getUint32(o+4));
const res=(p,c)=>api.result?api.result(p,c):{ok:c===1,text:c===1?'成功':'返回码 '+c};

// 卡洛斯信息 14807（5×u16 + u16 n + n×u32 + u32 + u8 + u32，与 15502/21505 同构）
const b=call(14807);if(!b)return;
const dv=DV(b);
api.log('卡洛斯: 次数 '+u16(dv,0)+'，已用 '+u16(dv,2)+'，可买 '+u16(dv,4)+'，飞机等级 '+u16(dv,6));
let o=10,n=u16(dv,8);let list=[];for(let i=0;i<n;i++){list.push(u32(dv,o));o+=4;}
api.log('列表: '+JSON.stringify(list)+'，胜利气体 '+(o+4<=b.length?u32(dv,o):0));

