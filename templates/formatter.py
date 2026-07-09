"""
消息格式化 — 将黄历和天气数据组合成精美的推送内容
同时生成微信模板数据和 HTML 邮件
"""

from providers.weather import get_weather_icon


def format_wechat_data(lunar: dict, fortune: dict, weather: dict) -> dict:
    """
    生成微信模板消息数据。
    对应微信模板中的字段，需要先在测试号创建匹配的模板。

    推荐微信模板内容:
        {{title.DATA}}
        {{date.DATA}}
        {{weather.DATA}}
        {{fortune.DATA}}
        {{lucky.DATA}}
        {{avoid.DATA}}
        {{tip.DATA}}
    """
    now = weather.get("now", {})
    daily = weather.get("daily", [])
    air = weather.get("air", {})

    # 天气一行
    weather_line = _build_weather_line(now, air)

    # 运势一行
    fortune_line = f"{fortune['day_emoji']} {fortune['day_quality']}日 · 宜 {fortune['recommend']}"

    # 幸运指引
    lucky_line = f"🎨 {fortune['lucky_color']} | 🧭 {fortune['lucky_dir']}"

    # 避忌
    avoid_line = f"⚠️ 忌: {fortune['avoid']}"

    # 温馨提示
    tip_line = _build_tip(lunar, weather)

    return {
        "title": f"☯️ {lunar['lunar_month']}{lunar['lunar_day']} · {lunar['weekday']}",
        "date": f"公历 {lunar['date']} | {lunar['zodiac']}年 | {lunar['day_officer']}",
        "weather": weather_line,
        "fortune": fortune_line,
        "lucky": lucky_line,
        "avoid": avoid_line,
        "tip": tip_line,
    }


def format_email_html(lunar: dict, fortune: dict, weather: dict) -> str:
    """
    生成精美的 HTML 邮件。
    """
    now = weather.get("now", {})
    daily = weather.get("daily", [])
    air = weather.get("air", {})
    life = weather.get("life_index", [])
    alerts = weather.get("alerts", [])
    city = weather.get("city", "您的城市")

    # 天气图标
    icon_code = now.get("icon", "100")
    weather_icon = get_weather_icon(icon_code)

    # 天气预警横幅
    alert_html = ""
    if alerts:
        for a in alerts:
            alert_html += f"""
            <div style="background:#ff4444;color:#fff;padding:10px 16px;
                        border-radius:8px;margin-bottom:12px;font-size:14px;">
                ⚠️ <b>{a['type']}</b>: {a['text'][:100]}...
            </div>"""

    # 未来天气
    forecast_rows = ""
    day_names = ["今天", "明天", "后天"]
    for i, d in enumerate(daily[:3]):
        dn = day_names[i] if i < len(day_names) else f"D+{i}"
        forecast_rows += f"""
            <tr>
                <td style="padding:6px 8px;font-weight:bold;">{dn}</td>
                <td style="padding:6px 8px;">{d['text_day']}</td>
                <td style="padding:6px 8px;">{d['temp_min']}° ~ {d['temp_max']}°</td>
                <td style="padding:6px 8px;">{d['wind_dir_day']} {d['wind_scale_day']}级</td>
                <td style="padding:6px 8px;">💧{d['humidity']}%</td>
            </tr>"""

    # 生活指数
    index_rows = ""
    for idx in life:
        index_rows += f"""
            <tr>
                <td style="padding:4px 8px;color:#666;">{idx['name']}</td>
                <td style="padding:4px 8px;font-weight:bold;">{idx['category']}</td>
                <td style="padding:4px 8px;color:#888;font-size:13px;">{idx['text']}</td>
            </tr>"""

    # 宜事列表
    good_items = ""
    for g in lunar["good_thing"][:8]:
        good_items += f'<span style="display:inline-block;background:#e8f5e9;color:#2e7d32;padding:4px 10px;margin:3px;border-radius:12px;font-size:13px;">✅ {g}</span>'

    # 忌事列表
    bad_items = ""
    for b in lunar["bad_thing"][:5]:
        bad_items += f'<span style="display:inline-block;background:#fce4ec;color:#c62828;padding:4px 10px;margin:3px;border-radius:12px;font-size:13px;">❌ {b}</span>'

    html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head><meta charset="utf-8"></head>
<body style="margin:0;padding:0;background:#f5f0eb;font-family:'PingFang SC','Microsoft YaHei',sans-serif;">
<table width="100%" cellpadding="0" cellspacing="0" style="max-width:560px;margin:0 auto;">

<!-- 头部 -->
<tr>
    <td style="background:linear-gradient(135deg,#2c1810,#5d3a1a);color:#d4a853;
              padding:28px 24px;text-align:center;border-radius:12px 12px 0 0;">
        <div style="font-size:36px;margin-bottom:6px;">☯️</div>
        <div style="font-size:24px;font-weight:bold;letter-spacing:4px;">
            {lunar['lunar_month']}{lunar['lunar_day']}
        </div>
        <div style="font-size:14px;color:#b8945c;margin-top:6px;">
            {lunar['lunar_year']}年 · 生肖{lunar['zodiac']} · {lunar['weekday']}
        </div>
        <div style="font-size:13px;color:#8c6a3d;margin-top:2px;">
            公历 {lunar['date']} | {lunar['day_officer']}日 | {lunar['stars_28']}
        </div>
    </td>
</tr>

<!-- 天气卡片 -->
<tr>
    <td style="background:#fff;padding:20px 24px;">
        <div style="font-size:16px;font-weight:bold;color:#333;margin-bottom:12px;">
            🌤️ 今日天气 · {city}
        </div>
        {alert_html}
        <div style="display:flex;align-items:center;gap:16px;margin-bottom:14px;">
            <span style="font-size:48px;">{weather_icon}</span>
            <div>
                <span style="font-size:42px;font-weight:bold;color:#333;">{now.get('temp', '--')}°</span>
                <span style="font-size:16px;color:#666;margin-left:4px;">{now.get('text', '--')}</span>
                <div style="font-size:13px;color:#888;margin-top:4px;">
                    体感 {now.get('feels_like', '--')}° | {now.get('wind_dir', '--')} {now.get('wind_scale', '--')}级 | 湿度 {now.get('humidity', '--')}%
                </div>
            </div>
        </div>
        <!-- 空气质量 -->
        <div style="background:#f0f7ff;padding:8px 14px;border-radius:8px;font-size:13px;color:#555;">
            🌬️ 空气: AQI {air.get('aqi', '--')} {air.get('category', '--')}
            | PM2.5: {air.get('pm2p5', '--')} | PM10: {air.get('pm10', '--')}
        </div>
    </td>
</tr>

<!-- 三日预报 -->
<tr>
    <td style="background:#fff;padding:0 24px 16px;">
        <table width="100%" cellpadding="0" cellspacing="0"
               style="border-collapse:collapse;font-size:13px;color:#444;">
            <tr style="background:#fafafa;">
                <td style="padding:6px 8px;font-weight:bold;color:#888;">日期</td>
                <td style="padding:6px 8px;font-weight:bold;color:#888;">天气</td>
                <td style="padding:6px 8px;font-weight:bold;color:#888;">温度</td>
                <td style="padding:6px 8px;font-weight:bold;color:#888;">风力</td>
                <td style="padding:6px 8px;font-weight:bold;color:#888;">湿度</td>
            </tr>
            {forecast_rows}
        </table>
    </td>
</tr>

<!-- 黄历宜忌 -->
<tr>
    <td style="background:#fff;padding:16px 24px;">
        <div style="font-size:16px;font-weight:bold;color:#333;margin-bottom:10px;">
            📿 今日黄历 · 宜忌等第: {lunar['level']}
        </div>
        <div style="margin-bottom:8px;">
            <div style="font-size:13px;color:#888;margin-bottom:4px;">✅ 宜</div>
            {good_items}
        </div>
        <div>
            <div style="font-size:13px;color:#888;margin-bottom:4px;">❌ 忌</div>
            {bad_items}
        </div>
    </td>
</tr>

<!-- 运势指南 -->
<tr>
    <td style="background:#fff;padding:16px 24px;">
        <div style="font-size:16px;font-weight:bold;color:#333;margin-bottom:10px;">
            🔮 今日运势指南
        </div>
        <table width="100%" cellpadding="0" cellspacing="0" style="font-size:14px;">
            <tr>
                <td style="padding:6px 0;color:#888;" width="80">当日吉神</td>
                <td style="padding:6px 0;color:#2e7d32;">{'、'.join(lunar['good_gods'][:3]) if lunar['good_gods'] else '—'}</td>
            </tr>
            <tr>
                <td style="padding:6px 0;color:#888;">当日凶煞</td>
                <td style="padding:6px 0;color:#c62828;">{'、'.join(lunar['bad_gods'][:3]) if lunar['bad_gods'] else '—'}</td>
            </tr>
            <tr>
                <td style="padding:6px 0;color:#888;">幸运色</td>
                <td style="padding:6px 0;">{fortune['lucky_color']}</td>
            </tr>
            <tr>
                <td style="padding:6px 0;color:#888;">吉神方位</td>
                <td style="padding:6px 0;">{fortune['lucky_dir']}</td>
            </tr>
            <tr>
                <td style="padding:6px 0;color:#888;">冲煞提醒</td>
                <td style="padding:6px 0;color:#e65100;">{fortune['clash_warning']}</td>
            </tr>
            <tr>
                <td style="padding:6px 0;color:#888;">彭祖百忌</td>
                <td style="padding:6px 0;font-size:13px;color:#666;">{lunar['peng_taboo']}</td>
            </tr>
        </table>
    </td>
</tr>

<!-- 五行信息 -->
<tr>
    <td style="background:#fff;padding:16px 24px;">
        <div style="font-size:16px;font-weight:bold;color:#333;margin-bottom:8px;">
            🖐️ 五行 · 九宫
        </div>
        <div style="font-size:13px;color:#555;line-height:1.8;">
            日柱八字: <b>{lunar['bazi_full']}</b><br>
            今日五行: <b>{lunar['five_elements']}</b><br>
            纳音: {lunar['nayin']}<br>
            九宫飞星: {lunar['fly_star']}<br>
            下一节气: {lunar['next_solar_term']} ({lunar['next_solar_term_date']})
        </div>
    </td>
</tr>

<!-- 生活指数 -->
{'<tr><td style="background:#fff;padding:16px 24px;"><div style="font-size:16px;font-weight:bold;color:#333;margin-bottom:8px;">🏃 生活指数</div><table width="100%" cellpadding="0" cellspacing="0" style="font-size:13px;">' + index_rows + '</table></td></tr>' if index_rows else ''}

<!-- 底部 -->
<tr>
    <td style="background:#2c1810;color:#8c6a3d;padding:20px 24px;text-align:center;
              border-radius:0 0 12px 12px;font-size:12px;">
        ☯️ 风水每日运道 · 仅供参考 · 心诚则灵<br>
        <span style="color:#5d3a1a;">数据来源: 和风天气 · cnlunar · 《钦定协纪辨方书》</span>
    </td>
</tr>

</table>
</body>
</html>"""

    return html


def format_console_output(lunar: dict, fortune: dict, weather: dict) -> str:
    """生成终端文字输出 (GitHub Actions 日志用)"""
    now = weather.get("now", {})
    daily = weather.get("daily", [])
    air = weather.get("air", {})
    city = weather.get("city", "您的城市")

    lines = []
    lines.append("=" * 50)
    lines.append(f"  ☯️  {lunar['lunar_month']}{lunar['lunar_day']} · {lunar['weekday']}")
    lines.append(f"  {lunar['lunar_year']}年 · 生肖{lunar['zodiac']}")
    lines.append(f"  公历 {lunar['date']} | {lunar['day_officer']} | {lunar['stars_28']}")
    lines.append("=" * 50)

    lines.append(f"\n  🌤️  天气 · {city}")
    lines.append(f"  {now.get('text', '--')} | {now.get('temp', '--')}°C | 湿度{now.get('humidity', '--')}%")
    lines.append(f"  {now.get('wind_dir', '--')} {now.get('wind_scale', '--')}级 | 体感{now.get('feels_like', '--')}°")
    lines.append(f"  AQI: {air.get('aqi', '--')} {air.get('category', '--')} | PM2.5: {air.get('pm2p5', '--')}")

    if daily:
        lines.append(f"\n  📅 未来天气")
        for d in daily[:3]:
            lines.append(f"  {d['date']}: {d['text_day']} {d['temp_min']}°~{d['temp_max']}°")

    lines.append(f"\n  📿 今日黄历 · {lunar['level']}")
    lines.append(f"  宜: {fortune['recommend']}")
    lines.append(f"  忌: {fortune['avoid']}")
    lines.append(f"  吉神: {'、'.join(lunar['good_gods'][:3]) if lunar['good_gods'] else '—'}")
    lines.append(f"  凶煞: {'、'.join(lunar['bad_gods'][:3]) if lunar['bad_gods'] else '—'}")

    lines.append(f"\n  🔮 运势指南")
    lines.append(f"  幸运色: {fortune['lucky_color']}")
    lines.append(f"  吉方: {fortune['lucky_dir']}")
    lines.append(f"  {fortune['clash_warning']}")

    lines.append(f"\n  🖐️  五行八字")
    lines.append(f"  八字: {lunar['bazi_full']}")
    lines.append(f"  五行: {lunar['five_elements']}")
    lines.append(f"  纳音: {lunar['nayin']}")
    lines.append(f"  九宫飞星: {lunar['fly_star']}")
    lines.append(f"  彭祖百忌: {lunar['peng_taboo']}")

    lines.append(f"\n" + "=" * 50)
    lines.append("  ☯️ 风水每日运道 · 心诚则灵")
    lines.append("=" * 50)

    return "\n".join(lines)


def _build_weather_line(now: dict, air: dict) -> str:
    """构造天气摘要行 (微信用)"""
    parts = []
    if now:
        icon = get_weather_icon(now.get("icon", "100"))
        parts.append(f"{icon} {now.get('text', '--')} {now.get('temp', '--')}°")
        parts.append(f"💧{now.get('humidity', '--')}%")
        parts.append(f"🌬{now.get('wind_dir', '--')}{now.get('wind_scale', '--')}级")
    if air:
        parts.append(f"AQI {air.get('aqi', '--')}")
    return " | ".join(parts) if parts else "天气数据获取中..."


def _build_tip(lunar: dict, weather: dict) -> str:
    """生成温馨提示"""
    tips = []
    now = weather.get("now", {})

    # 天气相关提醒
    temp_str = now.get("temp", "0")
    try:
        temp = float(temp_str) if temp_str else 0
    except (ValueError, TypeError):
        temp = 0

    if temp > 35:
        tips.append("☀️ 天气炎热，注意防暑降温")
    elif temp < 5:
        tips.append("🧣 天气寒冷，注意保暖")
    elif now.get("text", "") in ["雨", "阵雨", "雷阵雨", "中雨", "大雨"]:
        tips.append("🌂 今日有雨，出门带伞")

    # 节气提醒
    if lunar["solar_term_today"]:
        tips.append(f"📌 今日{lunar['solar_term_today']}，注意节气养生")

    # 冲煞提醒
    tips.append(lunar["clash_zodiac"])

    if not tips:
        tips.append("🙏 顺其自然，心诚则灵")

    return "；".join(tips[:3])
