"""
微信公众平台测试号推送
https://mp.weixin.qq.com/debug/cgi-bin/sandbox?t=sandbox/login
"""

import requests
from typing import Optional


WECHAT_TOKEN_URL = "https://api.weixin.qq.com/cgi-bin/token"
WECHAT_SEND_URL = "https://api.weixin.qq.com/cgi-bin/message/template/send"


def get_access_token(app_id: str, app_secret: str) -> Optional[str]:
    """获取微信 access_token"""
    try:
        resp = requests.get(
            WECHAT_TOKEN_URL,
            params={
                "grant_type": "client_credential",
                "appid": app_id,
                "secret": app_secret,
            },
            timeout=10,
        )
        data = resp.json()
        if "access_token" in data:
            return data["access_token"]
        print(f"[微信] 获取 access_token 失败: {data}")
    except Exception as e:
        print(f"[微信] 获取 access_token 异常: {e}")
    return None


def send_wechat_message(
    app_id: str,
    app_secret: str,
    open_id: str,
    template_id: str,
    data: dict,
    url: str = "",
) -> bool:
    """
    发送微信模板消息。

    Args:
        app_id: 测试号 appID
        app_secret: 测试号 appsecret
        open_id: 接收用户的 OpenID
        template_id: 模板 ID
        data: 模板数据字典，key 对应模板中的 {{xxx.DATA}}
        url: 点击跳转链接 (可选)

    Returns:
        是否发送成功
    """
    if not all([app_id, app_secret, open_id, template_id]):
        print("[微信] 配置不完整，跳过微信推送")
        return False

    token = get_access_token(app_id, app_secret)
    if not token:
        return False

    # 构造微信模板消息格式
    wechat_data = {}
    for key, value in data.items():
        wechat_data[key] = {"value": str(value), "color": _pick_color(key)}

    payload = {
        "touser": open_id,
        "template_id": template_id,
        "data": wechat_data,
    }
    if url:
        payload["url"] = url

    try:
        resp = requests.post(
            f"{WECHAT_SEND_URL}?access_token={token}",
            json=payload,
            timeout=10,
        )
        result = resp.json()
        if result.get("errcode") == 0:
            print("[微信] 推送成功 ✓")
            return True
        else:
            print(f"[微信] 推送失败: {result}")
            return False
    except Exception as e:
        print(f"[微信] 推送异常: {e}")
        return False


def _pick_color(key: str) -> str:
    """根据字段含义选择颜色"""
    color_map = {
        "title": "#173177",
        "weather": "#1e90ff",
        "date": "#666666",
        "fortune": "#ff6347",
        "lucky": "#ffa500",
        "avoid": "#999999",
        "tip": "#2e8b57",
    }
    for k, v in color_map.items():
        if k in key.lower():
            return v
    return "#333333"
