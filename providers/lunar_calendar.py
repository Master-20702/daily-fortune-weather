"""
黄历/风水数据提供器 — 基于 cnlunar 库
以《钦定协纪辨方书》为核心算法依据
"""

import datetime
import cnlunar


def get_lunar_data(dt: datetime.datetime = None) -> dict:
    """
    获取完整黄历数据，返回结构化字典。

    Args:
        dt: 日期时间对象，默认为当前时间

    Returns:
        包含农历、宜忌、神煞、五行、星宿等完整数据的字典
    """
    if dt is None:
        dt = datetime.datetime.now()

    lunar = cnlunar.Lunar(dt, godType='8char')

    # --- 基础信息 ---
    data = {
        "date": dt.strftime("%Y-%m-%d"),
        "time": dt.strftime("%H:%M"),
        "weekday": lunar.weekDayCn,  # 星期一/二...

        # 农历
        "lunar_year": lunar.lunarYearCn,       # 二〇二六
        "lunar_month": lunar.lunarMonthCn,     # 五月
        "lunar_day": lunar.lunarDayCn,         # 廿五
        "lunar_full": f"{lunar.lunarYearCn}年{lunar.lunarMonthCn}{lunar.lunarDayCn}",
        "is_leap_month": lunar.isLunarLeapMonth,
        "zodiac": lunar.chineseYearZodiac,      # 生肖 (如: 马)

        # 八字四柱
        "bazi_year": lunar.year8Char,
        "bazi_month": lunar.month8Char,
        "bazi_day": lunar.day8Char,
        "bazi_hour": lunar.twohour8Char,
        "bazi_full": f"{lunar.year8Char} {lunar.month8Char} {lunar.day8Char} {lunar.twohour8Char}",

        # 星座
        "constellation": lunar.starZodiac,
        "season": lunar.lunarSeason,

        # --- 神煞宜忌 ---
        "level": lunar.todayLevelName,          # 宜忌等第
        "good_thing": lunar.goodThing,          # 宜事列表
        "bad_thing": lunar.badThing,            # 忌事列表
        "good_gods": lunar.goodGodName,         # 今日吉神
        "bad_gods": lunar.badGodName,           # 今日凶煞

        # --- 建除十二神 ---
        "day_officer": _format_day_officer(lunar.get_today12DayOfficer()),
        "day_officer_name": _get_officer_name(lunar.get_today12DayOfficer()),
        "day_officer_color": _get_officer_color(lunar.get_today12DayOfficer()),

    # --- 五行 (格式化) ---
        "five_elements_raw": lunar.get_today5Elements(),

        # --- 二十八星宿 ---
        "stars_28": lunar.get_the28Stars(),

        # --- 彭祖百忌 ---
        "peng_taboo": lunar.get_pengTaboo(long=4, delimit='；'),

        # --- 五行 ---
        "five_elements": lunar.get_today5Elements(),
        "nayin": lunar.get_nayin(),             # 纳音

        # --- 九宫飞星 ---
        "fly_star": lunar.get_the9FlyStar(),

        # --- 吉神方位 ---
        "lucky_direction": lunar.get_luckyGodsDirection(),

        # --- 胎神 ---
        "fetal_god": lunar.get_fetalGod(),

        # --- 冲煞 ---
        "clash_zodiac": lunar.chineseZodiacClash,  # 冲生肖

        # --- 三合/六合 ---
        "zodiac_mark3": lunar.zodiacMark3List,
        "zodiac_mark6": lunar.zodiacMark6,

        # --- 时辰凶吉 ---
        "twohour_lucky": lunar.get_twohourLuckyList(),

        # --- 节气 ---
        "solar_term_today": lunar.todaySolarTerms,
        "next_solar_term": lunar.nextSolarTerm,
        "next_solar_term_date": _format_date(lunar.nextSolarTermDate) if lunar.nextSolarTermDate else None,

        # --- 节日 ---
        "legal_holidays": lunar.get_legalHolidays(),
        "other_holidays": lunar.get_otherHolidays(),
        "lunar_holidays": lunar.get_otherLunarHolidays(),
    }

    # 后处理：格式化五行数据
    data["five_elements"] = _format_five_elements(data["five_elements_raw"])

    return data


def _format_date(value) -> str:
    """安全格式化日期，兼容 tuple 和 datetime 类型"""
    import datetime as _dt
    if isinstance(value, tuple):
        # cnlunar 返回 (month, day) 二元组
        if len(value) == 2:
            return f"{value[0]}月{value[1]}日"
        if len(value) >= 3:
            return f"{value[1]}月{value[2]}日"
    if isinstance(value, _dt.datetime):
        return value.strftime("%m月%d日")
    return str(value)


def _extract_day_element(five_elements: list) -> str:
    """
    从 cnlunar 的 get_today5Elements() 扁平列表中提取日柱天干五行。
    格式: ['天干', '甲', '属木', '地支', '申', '属金', '纳音', '水', '属水', ...]
    返回: '木', '火', '土', '金', '水' 之一
    """
    try:
        for i, item in enumerate(five_elements):
            if isinstance(item, str) and item.startswith("属"):
                return item[1:]  # '属木' → '木'
    except (IndexError, TypeError):
        pass
    return "土"  # 默认


def _format_five_elements(raw: list) -> str:
    """将五行的扁平列表格式化为可读字符串"""
    try:
        result = []
        i = 0
        while i < len(raw):
            label = raw[i]
            if i + 2 < len(raw):
                value = raw[i + 1]
                attr = raw[i + 2]
                if isinstance(attr, str) and attr.startswith("属"):
                    result.append(f"{label}{value}({attr[1:]})")
                    i += 3
                    continue
            result.append(str(label))
            i += 1
        return " ".join(result)
    except Exception:
        return ", ".join(str(x) for x in raw)


def _format_day_officer(officer) -> str:
    """格式化建除十二神 (可能是 tuple 或 str)"""
    if isinstance(officer, tuple):
        return f"{officer[0]}日 · {officer[1]} · {officer[2]}"
    return str(officer)


def _get_officer_name(officer) -> str:
    """从建除十二神中提取神名"""
    if isinstance(officer, tuple):
        return officer[0]
    return str(officer)


def _get_officer_color(officer) -> str:
    """判断建除十二神的黄道吉凶"""
    if isinstance(officer, tuple) and len(officer) >= 3:
        if "黄道" in str(officer[2]):
            return "吉"
        if "黑道" in str(officer[2]):
            return "凶"
    return "参考"


def get_fortune_summary(lunar_data: dict) -> dict:
    """
    根据黄历数据生成每日运势摘要。

    Args:
        lunar_data: get_lunar_data() 返回的字典

    Returns:
        运势摘要字典
    """
    summary = {}

    # 根据建除十二神黄道黑道判断吉凶
    officer_color = lunar_data.get("day_officer_color", "")
    if officer_color == "吉":
        summary["day_quality"] = "吉"
        summary["day_emoji"] = "🌟"
    elif officer_color == "凶":
        summary["day_quality"] = "慎"
        summary["day_emoji"] = "⚠️"
    else:
        summary["day_quality"] = "平"
        summary["day_emoji"] = "⚖️"

    # 推荐宜事 TOP 3
    good = lunar_data["good_thing"][:3] if lunar_data["good_thing"] else ["静养", "读书", "修身"]
    summary["recommend"] = "、".join(good)

    # 避忌提醒 TOP 3
    bad = lunar_data["bad_thing"][:3] if lunar_data["bad_thing"] else []
    summary["avoid"] = "、".join(bad) if bad else "诸事可行，百无禁忌"

    # 幸运方位
    directions = lunar_data["lucky_direction"]
    if directions:
        summary["lucky_dir"] = "、".join(directions[:3])
    else:
        summary["lucky_dir"] = "随缘而行"

    # 幸运色 (基于日柱天干五行)
    day_element = _extract_day_element(lunar_data["five_elements_raw"])
    color_map = {
        "木": "青绿色系 🟢",
        "火": "红色系 🔴",
        "土": "黄色系 🟡",
        "金": "白色系 ⚪",
        "水": "蓝黑色系 🔵",
    }
    summary["lucky_color"] = color_map.get(day_element, "柔和色系")

    # 冲煞提醒
    summary["clash_warning"] = f"今日冲{lunar_data['clash_zodiac']}，该生肖宜低调行事"

    return summary
