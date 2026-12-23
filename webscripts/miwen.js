const H={u8:v=>(v&255).toString(16).padStart(2,'0'),u16:v=>H.u8(v>>8)+H.u8(v),u32:v=>H.u16(v>>>16)+H.u16(v),u64:v=>{let x=BigInt(v);return H.u32(Number((x>>32n)&0xffffffffn))+H.u32(Number(x&0xffffffffn));}};
const U=api.uid?api.uid():0;
const call=(p,args,ms)=>{const r=api.call(p,args||'',ms||8000);if(!r.ok){api.err('请求失败: '+r.err);return null;}return new Uint8Array(r.hex.length/2).map((_,i)=>parseInt(r.hex.substr(i*2,2),16));};
const DV=b=>new DataView(b.buffer,b.byteOffset,b.byteLength);
const u16=(dv,o)=>dv.getUint16(o),u32=(dv,o)=>dv.getUint32(o),u64=(dv,o)=>BigInt(dv.getUint32(o))*4294967296n+BigInt(dv.getUint32(o+4));
const res=(p,c)=>api.result?api.result(p,c):{ok:c===1,text:c===1?'成功':'返回码 '+c};

// 秘闻信息 24001：u16 n1 + n1×u16 + u16 n2 + n2×u16 + u16
const b=call(24001);if(!b)return;
const dv=DV(b);let o=0;
const n1=u16(dv,o);o+=2;const skills=[];for(let i=0;i<n1;i++){skills.push(u16(dv,o));o+=2;}
const n2=u16(dv,o);o+=2;const totems=[];for(let i=0;i<n2;i++){totems.push(u16(dv,o));o+=2;}
api.ok('秘闻技能('+n1+'): '+skills.join(' '));
api.ok('秘闻图腾('+n2+'): '+totems.join(' '));
if(o+2<=b.length)api.log('其他数值: '+u16(dv,o));

