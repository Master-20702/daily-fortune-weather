"""
邮件推送 — 支持 QQ邮箱 / 163邮箱 / Gmail 等 SMTP 服务
"""

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.header import Header


def send_email(
    smtp_host: str,
    smtp_port: int,
    sender: str,
    password: str,
    receiver: str,
    subject: str,
    html_content: str,
) -> bool:
    """
    发送 HTML 邮件。

    Args:
        smtp_host: SMTP 服务器地址
        smtp_port: SMTP 端口 (587=STARTTLS, 465=SSL)
        sender: 发件人邮箱
        password: SMTP 密码/授权码
        receiver: 收件人邮箱
        subject: 邮件主题
        html_content: HTML 邮件正文

    Returns:
        是否发送成功
    """
    if not all([smtp_host, sender, password, receiver]):
        print("[邮件] 配置不完整，跳过邮件推送")
        return False

    msg = MIMEMultipart("alternative")
    msg["Subject"] = Header(subject, "utf-8")
    msg["From"] = sender
    msg["To"] = receiver

    msg.attach(MIMEText(html_content, "html", "utf-8"))

    try:
        if smtp_port == 465:
            server = smtplib.SMTP_SSL(smtp_host, smtp_port, timeout=15)
        else:
            server = smtplib.SMTP(smtp_host, smtp_port, timeout=15)
            server.starttls()

        server.login(sender, password)
        server.sendmail(sender, [receiver], msg.as_string())
        server.quit()
        print("[邮件] 推送成功 ✓")
        return True
    except Exception as e:
        print(f"[邮件] 推送失败: {e}")
        return False
