// 角色信息 —— TK_RoleData::cs_role_info (10101)
const id = api.proto('TK_RoleData::cs_role_info') || 10101;
const r = api.call(id, '', 8000);
if (!r.ok) { api.err('查询失败: ' + r.err); return; }
const b = api.bytes(r.hex);
const dv = new DataView(b.buffer);
const roleId = dv.getUint32(0);
const nl = dv.getUint16(4);
const name = new TextDecoder().decode(b.slice(6, 6 + nl));
api.ok('角色ID: ' + roleId);
api.ok('角色名: ' + name);
api.log('收到 ' + b.length + ' 字节');
