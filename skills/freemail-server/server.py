#!/usr/bin/env python3
"""
Freemail 临时邮箱服务
兼容 gemini-business2api 的 Freemail 协议
"""

import asyncio
import json
import os
import uuid
import re
from datetime import datetime, timedelta
from typing import Optional, List, Dict
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Query, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from aiosmtpd.controller import Controller
from aiosmtpd.smtp import SMTP
from email import message_from_bytes
from email.utils import parseaddr
import aiofiles

# 配置
DOMAIN = os.getenv("DOMAIN", "zorazeroyzz.top")
JWT_SECRET = os.getenv("JWT_SECRET", "your-secret-key-change-this")
MAIL_RETENTION_HOURS = int(os.getenv("MAIL_RETENTION_HOURS", "24"))
MAX_MAILBOXES = int(os.getenv("MAX_MAILBOXES", "1000"))
DATA_DIR = "/app/data"

# 确保数据目录存在
os.makedirs(DATA_DIR, exist_ok=True)

# 内存存储（生产环境建议用 Redis 或数据库）
mailboxes: Dict[str, dict] = {}  # email -> {created_at, emails: []}
emails: Dict[str, dict] = {}     # email_id -> email_data

security = HTTPBearer(auto_error=False)


def generate_token():
    """生成简单的 admin token"""
    return JWT_SECRET


def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """验证 JWT Token"""
    if not credentials:
        raise HTTPException(status_code=401, detail="Missing authorization header")
    if credentials.credentials != JWT_SECRET:
        raise HTTPException(status_code=403, detail="Invalid token")
    return credentials.credentials


class EmailData(BaseModel):
    id: str
    from_addr: str
    to_addr: str
    subject: str
    content: str
    html_content: Optional[str] = None
    created_at: datetime


class WebhookEmailData(BaseModel):
    """Cloudflare Worker 发送的邮件数据"""
    from_addr: str
    to_addr: str
    subject: str
    content: str
    html_content: Optional[str] = None
    timestamp: Optional[str] = None


class MailboxResponse(BaseModel):
    email: str
    created_at: datetime


# SMTP 邮件处理程序
class MailHandler:
    async def handle_DATA(self, server, session, envelope):
        """处理收到的邮件"""
        try:
            # 解析邮件内容
            msg = message_from_bytes(envelope.content)
            
            # 获取收件人
            to_addr = envelope.rcpt_tos[0] if envelope.rcpt_tos else ""
            
            # 检查是否是有效邮箱
            if to_addr not in mailboxes:
                # 自动创建邮箱（如果符合域名）
                if to_addr.endswith(f"@{DOMAIN}") or DOMAIN in to_addr:
                    mailboxes[to_addr] = {
                        "created_at": datetime.now(),
                        "emails": []
                    }
                else:
                    return '550 Mailbox not found'
            
            # 解析邮件内容
            from_addr = envelope.mail_from or msg.get('From', 'unknown')
            subject = msg.get('Subject', 'No Subject')
            
            # 提取文本内容
            content = ""
            html_content = ""
            
            if msg.is_multipart():
                for part in msg.walk():
                    content_type = part.get_content_type()
                    if content_type == "text/plain":
                        try:
                            content = part.get_payload(decode=True).decode('utf-8', errors='ignore')
                        except:
                            pass
                    elif content_type == "text/html":
                        try:
                            html_content = part.get_payload(decode=True).decode('utf-8', errors='ignore')
                        except:
                            pass
            else:
                try:
                    content = msg.get_payload(decode=True).decode('utf-8', errors='ignore')
                except:
                    content = str(msg.get_payload())
            
            # 创建邮件记录
            email_id = str(uuid.uuid4())
            email_data = {
                "id": email_id,
                "from_addr": from_addr,
                "to_addr": to_addr,
                "subject": subject,
                "content": content[:10000],  # 限制大小
                "html_content": html_content[:50000] if html_content else None,
                "created_at": datetime.now()
            }
            
            # 保存邮件
            emails[email_id] = email_data
            mailboxes[to_addr]["emails"].append(email_id)
            
            # 清理旧邮件
            cleanup_old_emails()
            
            print(f"[SMTP] 收到邮件: {from_addr} -> {to_addr} | 主题: {subject[:50]}")
            return '250 OK'
            
        except Exception as e:
            print(f"[SMTP] 处理邮件错误: {e}")
            return '451 Error processing message'


def cleanup_old_emails():
    """清理过期邮件"""
    cutoff = datetime.now() - timedelta(hours=MAIL_RETENTION_HOURS)
    expired_emails = []
    
    for email_id, email_data in list(emails.items()):
        if email_data["created_at"] < cutoff:
            expired_emails.append(email_id)
    
    for email_id in expired_emails:
        del emails[email_id]
        # 从邮箱列表中移除
        for mailbox in mailboxes.values():
            if email_id in mailbox["emails"]:
                mailbox["emails"].remove(email_id)
    
    if expired_emails:
        print(f"[Cleanup] 清理了 {len(expired_emails)} 封过期邮件")


# FastAPI 应用
@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    # 启动时加载数据
    await load_data()
    
    # 启动 SMTP 服务器
    smtp_controller = Controller(MailHandler(), hostname='0.0.0.0', port=25)
    try:
        smtp_controller.start()
        print(f"[SMTP] 服务器启动在端口 25")
    except Exception as e:
        print(f"[SMTP] 启动失败 (可能需要root权限): {e}")
    
    print(f"=" * 50)
    print(f"Freemail 服务器已启动")
    print(f"域名: {DOMAIN}")
    print(f"API: http://0.0.0.0:8080")
    print(f"JWT Token: {JWT_SECRET[:20]}...")
    print(f"=" * 50)
    
    yield
    
    # 关闭时保存数据
    await save_data()
    smtp_controller.stop()


app = FastAPI(title="Freemail Server", lifespan=lifespan)


async def load_data():
    """从文件加载数据"""
    global mailboxes, emails
    try:
        if os.path.exists(f"{DATA_DIR}/mailboxes.json"):
            async with aiofiles.open(f"{DATA_DIR}/mailboxes.json", 'r') as f:
                content = await f.read()
                data = json.loads(content)
                # 转换时间字符串为 datetime
                for email, mb in data.get("mailboxes", {}).items():
                    mb["created_at"] = datetime.fromisoformat(mb["created_at"])
                    mailboxes[email] = mb
                for eid, edata in data.get("emails", {}).items():
                    edata["created_at"] = datetime.fromisoformat(edata["created_at"])
                    emails[eid] = edata
                print(f"[Data] 加载了 {len(mailboxes)} 个邮箱, {len(emails)} 封邮件")
    except Exception as e:
        print(f"[Data] 加载失败: {e}")


async def save_data():
    """保存数据到文件"""
    try:
        data = {
            "mailboxes": {},
            "emails": {}
        }
        for email, mb in mailboxes.items():
            data["mailboxes"][email] = {
                "created_at": mb["created_at"].isoformat(),
                "emails": mb["emails"]
            }
        for eid, edata in emails.items():
            data["emails"][eid] = {
                **edata,
                "created_at": edata["created_at"].isoformat()
            }
        
        async with aiofiles.open(f"{DATA_DIR}/mailboxes.json", 'w') as f:
            await f.write(json.dumps(data, default=str))
        print(f"[Data] 数据已保存")
    except Exception as e:
        print(f"[Data] 保存失败: {e}")


# API 端点
@app.post("/api/generate")
async def generate_mailbox(
    admin_token: str = Query(...),
    domain: Optional[str] = Query(None)
):
    """创建新邮箱"""
    if admin_token != JWT_SECRET:
        raise HTTPException(status_code=401, detail="Invalid token")
    
    if len(mailboxes) >= MAX_MAILBOXES:
        raise HTTPException(status_code=429, detail="Too many mailboxes")
    
    # 使用指定域名或默认域名
    use_domain = domain if domain and DOMAIN in domain else DOMAIN
    
    # 生成随机邮箱名
    import random, string
    username = ''.join(random.choices(string.ascii_lowercase + string.digits, k=12))
    email = f"{username}@{use_domain}"
    
    # 创建邮箱
    mailboxes[email] = {
        "created_at": datetime.now(),
        "emails": []
    }
    
    print(f"[API] 创建邮箱: {email}")
    return {"email": email, "mailbox": email}


@app.get("/api/emails")
async def get_emails(
    mailbox: str = Query(...),
    admin_token: str = Query(...)
):
    """获取邮件列表"""
    if admin_token != JWT_SECRET:
        raise HTTPException(status_code=401, detail="Invalid token")
    
    if mailbox not in mailboxes:
        return []
    
    # 返回邮件列表（不包含完整内容）
    result = []
    for email_id in mailboxes[mailbox]["emails"]:
        if email_id in emails:
            email_data = emails[email_id]
            result.append({
                "id": email_data["id"],
                "from": email_data["from_addr"],
                "subject": email_data["subject"],
                "created_at": email_data["created_at"].timestamp(),
                "preview": email_data["content"][:100] if email_data["content"] else ""
            })
    
    # 按时间倒序
    result.sort(key=lambda x: x["created_at"], reverse=True)
    return result


@app.get("/api/email/{email_id}")
async def get_email_detail(
    email_id: str,
    admin_token: str = Query(...)
):
    """获取单封邮件详情"""
    if admin_token != JWT_SECRET:
        raise HTTPException(status_code=401, detail="Invalid token")
    
    if email_id not in emails:
        raise HTTPException(status_code=404, detail="Email not found")
    
    email_data = emails[email_id]
    return {
        "id": email_data["id"],
        "from": email_data["from_addr"],
        "to": email_data["to_addr"],
        "subject": email_data["subject"],
        "content": email_data["content"],
        "html_content": email_data.get("html_content"),
        "created_at": email_data["created_at"].timestamp()
    }


@app.get("/api/domains")
async def get_domains(admin_token: str = Query(...)):
    """获取可用域名列表"""
    if admin_token != JWT_SECRET:
        raise HTTPException(status_code=401, detail="Invalid token")
    
    return [DOMAIN]


@app.post("/api/webhook/email")
async def receive_email_webhook(
    email_data: WebhookEmailData,
    authorization: str = Query(None)
):
    """接收 Cloudflare Worker 转发的邮件"""
    # 验证 token（从 query 参数或 header）
    token = authorization or ""
    if token != f"Bearer {JWT_SECRET}" and token != JWT_SECRET:
        raise HTTPException(status_code=401, detail="Invalid token")
    
    try:
        to_addr = email_data.to_addr
        
        # 自动创建邮箱（如果不存在）
        if to_addr not in mailboxes:
            mailboxes[to_addr] = {
                "created_at": datetime.now(),
                "emails": []
            }
        
        # 创建邮件记录
        email_id = str(uuid.uuid4())
        email_record = {
            "id": email_id,
            "from_addr": email_data.from_addr,
            "to_addr": to_addr,
            "subject": email_data.subject,
            "content": email_data.content[:10000],
            "html_content": email_data.html_content[:50000] if email_data.html_content else None,
            "created_at": datetime.now()
        }
        
        # 保存邮件
        emails[email_id] = email_record
        mailboxes[to_addr]["emails"].append(email_id)
        
        # 清理旧邮件
        cleanup_old_emails()
        
        # 异步保存数据
        asyncio.create_task(save_data())
        
        print(f"[Webhook] 收到邮件: {email_data.from_addr} -> {to_addr} | 主题: {email_data.subject[:50]}")
        return {"status": "ok", "email_id": email_id}
        
    except Exception as e:
        print(f"[Webhook] 处理邮件错误: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/health")
async def health_check():
    """健康检查"""
    return {
        "status": "ok",
        "domain": DOMAIN,
        "mailboxes": len(mailboxes),
        "emails": len(emails)
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8080)
