// 邮件未读数 —— TK_MailData::cs_mail_unread_num (11420)
const id = api.proto('TK_MailData::cs_mail_unread_num') || 11420;
const r = api.call(id, '', 8000);
if (!r.ok) { api.err('查询失败: ' + r.err); return; }
api.ok('邮件未读数 -> ' + r.hex);
