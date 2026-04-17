#!/usr/bin/env python3
"""
CASP Notification CLI - Python Implementation
基于 Python 的消息发送命令行工具
"""
import os
import sys
import yaml
import click
import requests
import hashlib
from typing import Optional, List, Dict, Any
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class TokenStore:
    """内存 Token 存储，自动管理 token 刷新"""
    access_token: Optional[str] = None
    expires_at: float = 0

    def get_token(self) -> Optional[str]:
        return self.access_token

    def set_token(self, token: str, expires_in: int):
        import time
        self.access_token = token
        self.expires_at = time.time() + expires_in - 60  # 提前60秒过期


@dataclass
class Receiver:
    """接收人"""
    user_id: str
    mobile: Optional[str] = None
    email: Optional[str] = None
    object_scope: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        d = {"userId": self.user_id}
        if self.mobile:
            d["mobile"] = self.mobile
        if self.email:
            d["email"] = self.email
        if self.object_scope:
            d["objectScope"] = self.object_scope
        return d


class CaspClient:
    """CASP API 客户端"""

    SEND_TYPE_MAP = {
        "0": "PORTAL_CAMPUS_DAILY",
        "1": "PORTAL_ONLY",
        "2": "CAMPUS_DAILY_ONLY",
        "3": "EMAIL",
        "4": "SMS",
        "5": "WECHAT_ENTERPRISE",
        "6": "DING_ENTERPRISE",
        "7": "WECHAT_SERVICE",
        "8": "WELINK",
    }

    MSG_TYPE_MAP = {
        "0": "COMMON",
        "1": "MUST",
        "2": "VERIFICATION_CODE",
    }

    def __init__(self, base_url: str, app_id: str, app_secret: str, token_store: Optional[TokenStore] = None):
        self.base_url = base_url.rstrip("/")
        self.app_id = app_id
        self.app_secret = app_secret
        self.token_store = token_store or TokenStore()

    def _get_access_token(self) -> str:
        """获取 accessToken"""
        url = f"{self.base_url}/token/gateway/accessToken"
        headers = {
            "appId": self.app_id,
            "appSecret": self.app_secret
        }
        response = requests.get(url, headers=headers, timeout=30)
        response.raise_for_status()
        data = response.json()

        # 支持多种响应格式
        if data.get("errcode") == "0":
            token = data.get("data")
        elif data.get("code") == 200 or data.get("status") == 200:
            token = data.get("accessToken") or data.get("result", {}).get("accessToken")
        else:
            raise Exception(f"获取 token 失败: {data}")

        if not token:
            raise Exception(f"响应中无 accessToken: {data}")

        expires_in = data.get("expiresIn", 7200)
        self.token_store.set_token(token, expires_in)
        return token

    def _ensure_token(self) -> str:
        """确保有有效 token"""
        import time
        if not self.token_store.access_token or time.time() >= self.token_store.expires_at:
            return self._get_access_token()
        return self.token_store.access_token

    def _generate_sign(self, access_token: str, first_user_id: str) -> str:
        """生成签名: MD5(accessToken + 第一个 receivers.userId) 32位小写"""
        raw = f"{access_token}{first_user_id}"
        return hashlib.md5(raw.encode()).hexdigest().lower()

    def send_message(
        self,
        content: str,
        user_ids: List[str],
        subject: Optional[str] = None,
        send_type: str = "0",
        msg_type: str = "0",
        expired_time: Optional[str] = None,
        pc_url: Optional[str] = None,
        mobile_url: Optional[str] = None,
        url_desc: Optional[str] = None,
        wx_send_type: Optional[str] = None,
        receiver_type: str = "1",
        cc: Optional[List[Receiver]] = None,
        bcc: Optional[List[Receiver]] = None,
        is_mail_copy: int = 0,
        attachments: Optional[List[str]] = None,
        **ext_params
    ) -> Dict[str, Any]:
        """发送消息"""
        if not user_ids:
            raise ValueError("至少需要一个接收人")

        # 获取 token
        access_token = self._ensure_token()

        # 构造请求体
        payload: Dict[str, Any] = {
            "content": content,
            "sendType": send_type,
            "msgType": msg_type,
            "receiverType": receiver_type,
        }

        if subject:
            payload["subject"] = subject
        if expired_time and msg_type == "1":
            payload["expiredTime"] = expired_time
        if pc_url:
            payload["pcUrl"] = pc_url
        if mobile_url:
            payload["mobileUrl"] = mobile_url
        if url_desc:
            payload["urlDesc"] = url_desc
        if wx_send_type:
            payload["wxSendType"] = wx_send_type
        if attachments:
            payload["attachments"] = attachments

        # 接收人
        if receiver_type == "1":
            payload["receivers"] = [{"userId": uid} for uid in user_ids]
        elif receiver_type == "2":
            payload["groups"] = user_ids
        elif receiver_type == "3":
            payload["departments"] = user_ids

        # 邮件抄送/密送
        if is_mail_copy == 1:
            payload["isMailCopy"] = 1
            if cc:
                payload["cc"] = [r.to_dict() for r in cc]
            if bcc:
                payload["bcc"] = [r.to_dict() for r in bcc]

        # 额外参数
        if ext_params:
            payload["extParams"] = ext_params

        # 生成签名 (放在请求体中)
        sign = self._generate_sign(access_token, user_ids[0])
        payload["sign"] = sign

        # 发送请求
        url = f"{self.base_url}/mp/restful/v2/message/send"
        headers = {
            "appId": self.app_id,
            "accessToken": access_token,
            "Content-Type": "application/json"
        }

        response = requests.post(url, json=payload, headers=headers, timeout=30)
        response.raise_for_status()
        return response.json()


def load_config(config_path: str) -> Dict[str, Any]:
    """加载配置文件"""
    cfg = {"base_url": "", "app_id": "", "app_secret": ""}

    if not os.path.exists(config_path):
        return cfg

    try:
        with open(config_path, "r", encoding="utf-8") as f:
            content = f.read()

        for line in content.split("\n"):
            line = line.strip()
            if line.startswith("base-url:") and ":" in line:
                val = line.split(":", 1)[1].strip()
                if val:
                    cfg["base_url"] = val.strip('"\'')
            elif line.startswith("app-id:") and ":" in line:
                val = line.split(":", 1)[1].strip()
                if val:
                    cfg["app_id"] = val.strip('"\'')
            elif line.startswith("app-secret:") and ":" in line:
                val = line.split(":", 1)[1].strip()
                if val:
                    cfg["app_secret"] = val.strip('"\'')
    except Exception:
        pass

    return cfg


def resolve(val: Optional[str], config_val: str) -> str:
    """命令行参数优先，其次配置文件"""
    return val if val else config_val


@click.group()
@click.version_option(version="1.0.0", prog_name="casp-notification-cli")
def cli():
    """CASP 消息发送命令行工具"""
    pass


@cli.command()
@click.option("-c", "--config", "config_path", default="config.yaml", help="配置文件路径")
@click.option("--base-url", help="API Base URL")
@click.option("--app-id", help="App ID")
@click.option("--app-secret", help="App Secret")
@click.option("-C", "--content", required=True, help="消息内容")
@click.option("-s", "--subject", help="消息主题")
@click.option("-t", "--user-ids", required=True, help="接收人用户ID，逗号分隔")
@click.option("-T", "--send-type", default="0", type=click.Choice(["0", "1", "2", "3", "4", "5", "6", "7", "8"]), help="发送类型: 0=PC+Mobile, 1=PC, 2=Mobile, 3=Email, 4=SMS, 5=微信, 6=钉钉, 7=微信服务号, 8=WeLink")
@click.option("-m", "--msg-type", default="0", type=click.Choice(["0", "1", "2"]), help="消息类型: 0=普通, 1=必读, 2=验证码")
@click.option("--expired-time", help="必读消息截止时间 (yyyy-MM-dd HH:mm:ss)")
@click.option("--pc-url", help="PC端点击跳转URL")
@click.option("--mobile-url", help="移动端点击跳转URL")
@click.option("--url-desc", help="链接描述")
@click.option("--wx-send-type", type=click.Choice(["text", "textcard", "news", "button"]), help="微信消息类型 (sendType=5时)")
@click.option("--json", is_flag=True, help="JSON格式输出")
def send(config_path, base_url, app_id, app_secret, content, subject, user_ids, send_type, msg_type,
         expired_time, pc_url, mobile_url, url_desc, wx_send_type, json):
    """发送消息"""

    # 加载配置
    cfg = load_config(config_path)

    # 解析参数
    base_url = resolve(base_url, cfg["base_url"])
    app_id = resolve(app_id, cfg["app_id"])
    app_secret = resolve(app_secret, cfg["app_secret"])

    # 验证必填参数
    if not base_url:
        click.echo("错误: base-url 为必填，请通过 --base-url 或 config.yaml 设置", err=True)
        sys.exit(1)
    if not app_id:
        click.echo("错误: app-id 为必填，请通过 --app-id 或 config.yaml 设置", err=True)
        sys.exit(1)
    if not app_secret:
        click.echo("错误: app-secret 为必填，请通过 --app-secret 或 config.yaml 设置", err=True)
        sys.exit(1)

    # 解析用户ID
    uid_list = [u.strip() for u in user_ids.split(",") if u.strip()]
    if not uid_list:
        click.echo("错误: 至少需要一个接收人", err=True)
        sys.exit(1)

    # 创建客户端并发送
    try:
        client = CaspClient(base_url, app_id, app_secret)
        result = client.send_message(
            content=content,
            user_ids=uid_list,
            subject=subject,
            send_type=send_type,
            msg_type=msg_type,
            expired_time=expired_time,
            pc_url=pc_url,
            mobile_url=mobile_url,
            url_desc=url_desc,
            wx_send_type=wx_send_type,
        )

        status = result.get("status")
        msg = result.get("msg", "")
        msg_id = result.get("msgId", "")

        if json:
            import json as json_module
            click.echo(json_module.dumps({
                "status": status,
                "msg": msg,
                "msgId": msg_id
            }, ensure_ascii=False))
        else:
            if status == 200:
                click.echo(f"SUCCESS: 消息发送成功, msgId={msg_id}")
            else:
                click.echo(f"FAILED: status={status}, msg={msg}, msgId={msg_id}", err=True)
                sys.exit(1)

    except requests.RequestException as e:
        click.echo(f"请求错误: {e}", err=True)
        sys.exit(1)
    except Exception as e:
        click.echo(f"错误: {e}", err=True)
        sys.exit(1)


if __name__ == "__main__":
    cli()