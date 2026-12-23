// 邮件未读数 —— TK_MailData::cs_mail_unread_num (11420)
// 响应结构: u16 分页数 n + n 个 u8（每页未读数）
const id = api.proto('TK_MailData::cs_mail_unread_num') || 11420;
const r = api.call(id, '', 8000);
if (!r.ok) { api.err('查询失败: ' + r.err); return; }
const b = api.bytes(r.hex);
if (b.length < 2) { api.err('响应异常: ' + r.hex); return; }
const n = (b[0] << 8) | b[1];
const pages = [];
for (let i = 0; i < n && i + 2 < b.length; i++) pages.push(b[2 + i]);
const total = pages.reduce((a, c) => a + c, 0);
api.ok('未读邮件: ' + total + ' 封');
api.log('各页未读: ' + pages.map((v, i) => '第' + (i + 1) + '页 ' + v + ' 封').join('，'));
