# ☯️ 风水每日运道 · 天气预报 <br><small>Daily Fengshui Fortune & Weather Forecast</small>

> 融合中国传统风水文化与现代气象数据，每日自动推送 | A daily digest blending traditional Chinese metaphysics with modern weather data.

每日自动推送：**黄历宜忌 + 八字五行 + 二十八星宿 + 天气 + AQI + 生活指数**  
Daily push: *Chinese Almanac · Bazi (Four Pillars) · 28 Lunar Mansions · Weather · AQI · Life Index*

支持 **微信模板消息** 和 **HTML 邮件** 双通道推送，通过 GitHub Actions 零成本定时执行。  
Dual-channel delivery via **WeChat template message** and **styled HTML email**, running on GitHub Actions at zero cost.

---

## 效果预览 · Preview

### 微信推送 · WeChat Push
```
┌─────────────────────────────┐
│ ☯️ 五月廿五 · 星期四         │
│ 公历 2026-07-09 | 马年 | 执日 │
│ 🌧️ 小雨 28° | 💧75% | AQI 42 │
│ ⚖️ 平日 · 宜 祭祀、出行、修造 │
│ 🎨 红色系 | 🧭 正南、西南      │
│ ⚠️ 忌: 开市、嫁娶             │
│ ☀️ 今日夏至，注意节气养生      │
└─────────────────────────────┘
```

### 邮件推送 · Email Push
精美的 HTML 邮件，包含完整天气卡片、三日预报、黄历宜忌、五行八字、九宫飞星、生活指数等。  
A beautifully styled HTML email with weather cards, 3-day forecast, daily fortune, Bazi chart, flying stars, and life indices.

---

## 快速开始 · Quick Start

### 1. 克隆项目 · Clone

```bash
git clone https://github.com/<your-username>/fengshui-daily.git
cd fengshui-daily
```

### 2. 安装依赖 · Install

```bash
pip install -r requirements.txt
```

### 3. 获取 API 密钥 · Get API Keys

#### 🌤️ 和风天气 · QWeather (Free)
1. 注册 / Sign up at [dev.qweather.com](https://dev.qweather.com/)
2. 创建应用 → 获取 API Key（免费版每日 1000 次 / 1000 calls/day free）
3. 在 [Location List](https://github.com/qwd/LocationList) 查找你城市的 Location ID / Find your city's Location ID

#### 💬 微信测试号 · WeChat Test Account (Free)
1. 打开 [微信公众平台测试号](https://mp.weixin.qq.com/debug/cgi-bin/sandbox?t=sandbox/login) / Open WeChat Official Account Sandbox
2. 微信扫码登录 → 获得 **appID** 和 **appsecret** / Scan to login → get **appID** & **appsecret**
3. 扫码关注测试号 → 获得你的 **OpenID** / Scan to follow → get your **OpenID**
4. 在页面下方「模板消息接口」创建模板 / Create a template in "Template Message" section:
   ```
   {{title.DATA}}
   {{date.DATA}}
   {{weather.DATA}}
   {{fortune.DATA}}
   {{lucky.DATA}}
   {{avoid.DATA}}
   {{tip.DATA}}
   ```
   创建后获得 **模板 ID** / Get the **Template ID** after creation

#### 📧 QQ 邮箱授权码 · Email SMTP
1. 登录 QQ 邮箱 → 设置 → 账户 → POP3/SMTP 服务 / Login QQ Mail → Settings → Account → POP3/SMTP
2. 开启服务 → 生成**授权码**（不是 QQ 密码）/ Enable → generate **authorization code** (NOT your QQ password)
3. Gmail/163/etc. also supported — just update SMTP host & port in config

### 4. 配置 · Configure

```bash
cp .env.example .env
# 编辑 .env 填入所有密钥 / Edit .env with your keys
```

本地测试 / Local test:
```bash
python main.py
```

### 5. 部署到 GitHub Actions · Deploy

1. 推送代码到 GitHub / Push to GitHub
2. 在仓库 `Settings → Secrets and variables → Actions` 中添加 / Add all secrets:
   - `QWEATHER_API_KEY`
   - `CITY_LOCATION_ID`
   - `CITY_NAME`
   - `WECHAT_APP_ID` / `WECHAT_APP_SECRET` / `WECHAT_OPEN_ID` / `WECHAT_TEMPLATE_ID`
   - `EMAIL_ENABLED` / `EMAIL_SMTP_HOST` / `EMAIL_SMTP_PORT` / `EMAIL_SENDER` / `EMAIL_PASSWORD` / `EMAIL_RECEIVER`
   - `PUSH_WECHAT` / `PUSH_EMAIL`
3. GitHub Actions 每天北京时间 **7:57 AM** 自动运行 / Auto-runs daily at **7:57 AM Beijing Time (UTC+8)**

---

## 项目结构 · Structure

```
├── main.py                     # 主入口 · Entry point
├── requirements.txt            # Python 依赖 · Dependencies
├── .env.example               # 配置模板 · Config template
├── providers/
│   ├── lunar_calendar.py      # 黄历数据 · Almanac (cnlunar)
│   └── weather.py             # 天气数据 · Weather (QWeather)
├── notifiers/
│   ├── wechat.py              # 微信推送 · WeChat push
│   └── email_notifier.py      # 邮件推送 · Email SMTP
├── templates/
│   └── formatter.py           # 消息格式化 · Message formatting
└── .github/workflows/
    └── daily-push.yml         # 定时任务 · Cron schedule
```

## 数据来源 · Data Sources

| 数据 · Data | 来源 · Source |
|-------------|---------------|
| 农历 / 八字 / 宜忌 / 星宿 / 五行<br>Lunar · Bazi · Almanac · Mansions · Elements | [cnlunar](https://github.com/jymusic0663/cnlunar) — 以《钦定协纪辨方书》为核心<br>Based on *Xieji Bianfang Shu* (Qing Dynasty) |
| 天气 / AQI / 生活指数<br>Weather · AQI · Life Index | [和风天气 QWeather API](https://dev.qweather.com/) |
| 推送渠道 · Push Channels | 微信测试号 · SMTP Email |

## License

MIT — 仅供娱乐参考，命运掌握在自己手中 🙏  
For entertainment only. Your destiny is in your own hands.
