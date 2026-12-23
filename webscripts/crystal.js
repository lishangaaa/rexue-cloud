const H={u8:v=>(v&255).toString(16).padStart(2,'0'),u16:v=>H.u8(v>>8)+H.u8(v),u32:v=>H.u16(v>>>16)+H.u16(v),u64:v=>{let x=BigInt(v);return H.u32(Number((x>>32n)&0xffffffffn))+H.u32(Number(x&0xffffffffn));}};
const U=api.uid?api.uid():0;
const call=(p,args,ms)=>{const r=api.call(p,args||'',ms||8000);if(!r.ok){api.err('请求失败: '+r.err);return null;}return new Uint8Array(r.hex.length/2).map((_,i)=>parseInt(r.hex.substr(i*2,2),16));};
const DV=b=>new DataView(b.buffer,b.byteOffset,b.byteLength);
const u16=(dv,o)=>dv.getUint16(o),u32=(dv,o)=>dv.getUint32(o),u64=(dv,o)=>BigInt(dv.getUint32(o))*4294967296n+BigInt(dv.getUint32(o+4));
const res=(p,c)=>api.result?api.result(p,c):{ok:c===1,text:c===1?'成功':'返回码 '+c};

// 晶体信息 21306(uid)：u8 码 + u64 uid + u8 + u16 n + n×20B
if(!U){api.err('请先在「高级设置」填写精灵 UID');return;}
const b=call(21306,H.u64(U));if(!b)return;
if(b.length<12){api.ok('晶体信息: 返回码 '+b[0]);return;}
const dv=DV(b);
const n=u16(dv,10);
api.ok('晶体信息: 返回码 '+b[0]+'，共 '+n+' 种');
let o=12;
for(let i=0;i<n&&o+20<=b.length;i++,o+=20)api.log('  类型'+b[o]+': 品质 '+b[o+1]+' 等级 '+u16(dv,o+2));

