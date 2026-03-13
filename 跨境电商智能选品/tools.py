"""
跨境电商智能选品工具集

包含 5 个核心工具，覆盖：趋势分析、商品详情、竞品对标、利润测算、选品报告。
当前使用模拟数据（Mock），数据结构与真实 API（Jungle Scout / Keepa / Amazon SP-API）兼容，
后续可将每个函数内部的数据获取逻辑替换为真实 API 调用。
"""

import json
import random


# ─── 模拟数据库 ────────────────────────────────────────────────────────────────

_TRENDING_DB = {
    ("home_decor", "US"): [
        {"asin": "B08XYZ001", "keyword": "卡片式收纳架 card organizer rack", "bsr": 320, "monthly_sales": 5200, "avg_price": 18.99, "trend": "上升"},
        {"asin": "B08XYZ002", "keyword": "硅胶杯垫 silicone coaster set", "bsr": 580, "monthly_sales": 3800, "avg_price": 14.99, "trend": "稳定"},
        {"asin": "B08XYZ003", "keyword": "磁吸冰箱收纳盒 magnetic fridge organizer", "bsr": 750, "monthly_sales": 2900, "avg_price": 22.99, "trend": "上升"},
        {"asin": "B08XYZ004", "keyword": "竹制砧板套装 bamboo cutting board set", "bsr": 1100, "monthly_sales": 2100, "avg_price": 29.99, "trend": "稳定"},
        {"asin": "B08XYZ005", "keyword": "LED 壁挂装饰灯 LED wall decor light", "bsr": 1450, "monthly_sales": 1800, "avg_price": 24.99, "trend": "上升"},
    ],
    ("kitchen", "US"): [
        {"asin": "B09KIT001", "keyword": "硅胶烘焙垫 silicone baking mat", "bsr": 210, "monthly_sales": 6800, "avg_price": 12.99, "trend": "稳定"},
        {"asin": "B09KIT002", "keyword": "不锈钢保鲜盒套装 stainless steel food container", "bsr": 390, "monthly_sales": 4500, "avg_price": 34.99, "trend": "上升"},
        {"asin": "B09KIT003", "keyword": "折叠滤水篮 collapsible colander strainer", "bsr": 620, "monthly_sales": 3200, "avg_price": 16.99, "trend": "上升"},
        {"asin": "B09KIT004", "keyword": "调料罐套装 spice jar set with rack", "bsr": 880, "monthly_sales": 2700, "avg_price": 39.99, "trend": "稳定"},
        {"asin": "B09KIT005", "keyword": "硅胶锅铲套装 silicone spatula set", "bsr": 1200, "monthly_sales": 2200, "avg_price": 19.99, "trend": "上升"},
    ],
    ("pet_supplies", "US"): [
        {"asin": "B09PET001", "keyword": "宠物自动喂食器 automatic pet feeder", "bsr": 180, "monthly_sales": 7200, "avg_price": 45.99, "trend": "上升"},
        {"asin": "B09PET002", "keyword": "猫咪抓板窝 cat scratcher lounge", "bsr": 340, "monthly_sales": 5100, "avg_price": 28.99, "trend": "稳定"},
        {"asin": "B09PET003", "keyword": "宠物出行背包 pet carrier backpack", "bsr": 520, "monthly_sales": 3600, "avg_price": 52.99, "trend": "上升"},
        {"asin": "B09PET004", "keyword": "狗狗慢食碗 slow feeder dog bowl", "bsr": 760, "monthly_sales": 2800, "avg_price": 18.99, "trend": "稳定"},
        {"asin": "B09PET005", "keyword": "宠物牙刷套装 pet toothbrush kit", "bsr": 1050, "monthly_sales": 2000, "avg_price": 12.99, "trend": "上升"},
    ],
}

_PRODUCT_DB = {
    "B08XYZ001": {"title": "卡片式收纳架", "price": 18.99, "rating": 4.5, "reviews": 2100, "bsr": 320, "on_shelf_months": 18, "main_image": "card_organizer.jpg"},
    "B08XYZ002": {"title": "硅胶杯垫套装（6件）", "price": 14.99, "rating": 4.3, "reviews": 1450, "bsr": 580, "on_shelf_months": 24, "main_image": "coaster.jpg"},
    "B08XYZ003": {"title": "磁吸冰箱收纳盒（3件套）", "price": 22.99, "rating": 4.6, "reviews": 890, "bsr": 750, "on_shelf_months": 9, "main_image": "fridge_box.jpg"},
    "B09KIT001": {"title": "硅胶烘焙垫（2张）", "price": 12.99, "rating": 4.7, "reviews": 3200, "bsr": 210, "on_shelf_months": 36, "main_image": "baking_mat.jpg"},
    "B09KIT002": {"title": "不锈钢保鲜盒套装（10件）", "price": 34.99, "rating": 4.4, "reviews": 1680, "bsr": 390, "on_shelf_months": 15, "main_image": "container.jpg"},
    "B09PET001": {"title": "宠物自动喂食器 5L", "price": 45.99, "rating": 4.2, "reviews": 2800, "bsr": 180, "on_shelf_months": 22, "main_image": "feeder.jpg"},
}

_COMPETITOR_DB = {
    "card organizer rack": [
        {"asin": "B07CMP001", "title": "竞品A 收纳架", "price": 15.99, "rating": 4.1, "reviews": 3800, "negative_rate": 0.09, "monthly_new_reviews": 45},
        {"asin": "B07CMP002", "title": "竞品B 桌面收纳", "price": 21.99, "rating": 4.4, "reviews": 1200, "negative_rate": 0.06, "monthly_new_reviews": 22},
        {"asin": "B07CMP003", "title": "竞品C 卡片架", "price": 12.99, "rating": 3.8, "reviews": 650, "negative_rate": 0.15, "monthly_new_reviews": 12},
        {"asin": "B07CMP004", "title": "竞品D 多功能收纳", "price": 24.99, "rating": 4.6, "reviews": 520, "negative_rate": 0.05, "monthly_new_reviews": 18},
        {"asin": "B07CMP005", "title": "竞品E 竹制收纳架", "price": 19.99, "rating": 4.3, "reviews": 280, "negative_rate": 0.07, "monthly_new_reviews": 8},
    ],
    "silicone baking mat": [
        {"asin": "B07BAK001", "title": "竞品A 烘焙垫", "price": 10.99, "rating": 4.5, "reviews": 5200, "negative_rate": 0.05, "monthly_new_reviews": 60},
        {"asin": "B07BAK002", "title": "竞品B 防粘垫", "price": 14.99, "rating": 4.3, "reviews": 2100, "negative_rate": 0.08, "monthly_new_reviews": 30},
        {"asin": "B07BAK003", "title": "竞品C 耐高温垫", "price": 16.99, "rating": 4.6, "reviews": 980, "negative_rate": 0.04, "monthly_new_reviews": 15},
    ],
}

# FBA 费用参考表（按重量区间，单位美元）
_FBA_FEES = {
    "small": {"weight_max": 0.25, "fee": 3.22},
    "standard_s": {"weight_max": 0.5, "fee": 4.18},
    "standard_m": {"weight_max": 1.0, "fee": 4.75},
    "standard_l": {"weight_max": 2.0, "fee": 5.40},
    "standard_xl": {"weight_max": 3.0, "fee": 6.10},
    "large": {"weight_max": 10.0, "fee": 8.26},
}

# 各品类平台佣金比例
_REFERRAL_RATES = {
    "home_decor": 0.15,
    "kitchen": 0.15,
    "pet_supplies": 0.15,
    "electronics": 0.08,
    "clothing": 0.17,
    "toys": 0.15,
    "sports": 0.15,
    "default": 0.15,
}


# ─── 工具函数 ──────────────────────────────────────────────────────────────────

def search_trending_products(category: str, market: str) -> str:
    """搜索指定品类和市场的亚马逊趋势商品，返回 Top 5 潜力品

    Args:
        category: 商品品类，支持 home_decor / kitchen / pet_supplies 等
        market: 目标市场，支持 US / UK / DE
    """
    key = (category.lower(), market.upper())
    products = _TRENDING_DB.get(key)

    if not products:
        # 没有精确匹配时，随机返回一个品类的数据作为示例
        fallback_key = random.choice(list(_TRENDING_DB.keys()))
        products = _TRENDING_DB[fallback_key]
        note = f"（注意：暂无 {category}/{market} 的精确数据，以下为参考数据）\n"
    else:
        note = ""

    lines = [f"{note}亚马逊 {market} 市场「{category}」品类 Top 5 趋势商品：\n"]
    for i, p in enumerate(products, 1):
        lines.append(
            f"{i}. ASIN: {p['asin']}\n"
            f"   关键词: {p['keyword']}\n"
            f"   BSR 排名: #{p['bsr']}  月销量: {p['monthly_sales']} 件  "
            f"均价: ${p['avg_price']}  趋势: {p['trend']}"
        )
    return "\n".join(lines)


def get_product_details(asin: str) -> str:
    """获取亚马逊商品的详细数据，包括价格、评分、评论数、BSR、上架时长

    Args:
        asin: 亚马逊商品唯一编号（10位字母数字）
    """
    product = _PRODUCT_DB.get(asin.upper())

    if not product:
        # 模拟一条随机数据
        product = {
            "title": f"商品 {asin}",
            "price": round(random.uniform(10, 60), 2),
            "rating": round(random.uniform(3.8, 4.8), 1),
            "reviews": random.randint(200, 3000),
            "bsr": random.randint(100, 2000),
            "on_shelf_months": random.randint(6, 36),
        }

    return (
        f"商品详情 [{asin}]:\n"
        f"  标题: {product['title']}\n"
        f"  售价: ${product['price']}\n"
        f"  评分: {product['rating']} / 5.0\n"
        f"  评论数: {product['reviews']} 条\n"
        f"  BSR 排名: #{product['bsr']}\n"
        f"  上架时长: {product['on_shelf_months']} 个月"
    )


def analyze_competitors(keyword: str, limit: int) -> str:
    """分析指定关键词下的亚马逊竞品情况，评估竞争激烈程度

    Args:
        keyword: 产品搜索关键词（英文为主）
        limit: 返回的竞品数量（建议 3-10）
    """
    limit = int(limit)
    keyword_lower = keyword.lower()

    # 模糊匹配关键词
    matched_key = None
    for key in _COMPETITOR_DB:
        if any(word in keyword_lower for word in key.split()):
            matched_key = key
            break

    if matched_key:
        competitors = _COMPETITOR_DB[matched_key][:int(limit)]
    else:
        # 生成模拟竞品数据
        competitors = [
            {
                "asin": f"B07SIM{i:03d}",
                "title": f"竞品{chr(64+i)} {keyword}",
                "price": round(random.uniform(10, 50), 2),
                "rating": round(random.uniform(3.7, 4.8), 1),
                "reviews": random.randint(100, 5000),
                "negative_rate": round(random.uniform(0.04, 0.18), 2),
                "monthly_new_reviews": random.randint(5, 80),
            }
            for i in range(1, int(limit) + 1)
        ]

    prices = [c["price"] for c in competitors]
    avg_reviews = sum(c["reviews"] for c in competitors) / len(competitors)
    avg_negative = sum(c["negative_rate"] for c in competitors) / len(competitors)

    lines = [f"关键词「{keyword}」竞品分析（前 {len(competitors)} 名）：\n"]
    for i, c in enumerate(competitors, 1):
        lines.append(
            f"{i}. {c['title']} ({c['asin']})\n"
            f"   售价: ${c['price']}  评分: {c['rating']}  评论数: {c['reviews']}\n"
            f"   差评率: {c['negative_rate']*100:.1f}%  月新增评论: {c['monthly_new_reviews']} 条"
        )

    lines.append(
        f"\n竞争概况：\n"
        f"  定价区间: ${min(prices):.2f} - ${max(prices):.2f}\n"
        f"  平均评论数: {avg_reviews:.0f} 条\n"
        f"  平均差评率: {avg_negative*100:.1f}%\n"
        f"  竞争程度: {'激烈' if avg_reviews > 2000 else '中等' if avg_reviews > 500 else '较低'}"
    )
    return "\n".join(lines)


def calculate_fba_profit(product_cost: str, selling_price: str, category: str, weight_kg: str) -> str:
    """计算亚马逊 FBA 模式下的利润空间，扣除 FBA 物流费和平台佣金

    Args:
        product_cost: 商品采购成本（美元，如 "3.5"）
        selling_price: 亚马逊售价（美元，如 "18.99"）
        category: 商品品类（用于确定佣金比例，如 home_decor / kitchen）
        weight_kg: 商品重量（千克，如 "0.3"）
    """
    cost = float(product_cost)
    price = float(selling_price)
    weight = float(weight_kg)

    # 确定 FBA 费用
    fba_fee = 8.26  # 默认大件
    for tier in _FBA_FEES.values():
        if weight <= tier["weight_max"]:
            fba_fee = tier["fee"]
            break

    # 平台佣金
    referral_rate = _REFERRAL_RATES.get(category.lower(), _REFERRAL_RATES["default"])
    referral_fee = round(price * referral_rate, 2)

    # 净利润计算
    total_fees = fba_fee + referral_fee
    net_profit = round(price - cost - total_fees, 2)
    profit_margin = round(net_profit / price * 100, 1)
    roi = round(net_profit / cost * 100, 1)

    status = "✅ 利润达标" if profit_margin >= 30 else "⚠️ 利润偏低" if profit_margin >= 15 else "❌ 不建议选品"

    return (
        f"FBA 利润测算结果：\n"
        f"  售价:        ${price:.2f}\n"
        f"  采购成本:    -${cost:.2f}\n"
        f"  FBA 物流费:  -${fba_fee:.2f}  （重量 {weight} kg）\n"
        f"  平台佣金:    -${referral_fee:.2f}  （{referral_rate*100:.0f}% × ${price:.2f}）\n"
        f"  ─────────────────────\n"
        f"  净利润:       ${net_profit:.2f}\n"
        f"  利润率:       {profit_margin}%\n"
        f"  ROI:          {roi}%\n"
        f"  评估结果:     {status}"
    )


def generate_selection_report(products_json: str) -> str:
    """根据候选商品列表生成结构化的选品报告，包含评分矩阵和最终推荐

    Args:
        products_json: JSON 格式的候选商品列表，每项包含 keyword、bsr、monthly_sales、profit_margin、competition 字段
    """
    try:
        products = json.loads(products_json)
    except json.JSONDecodeError:
        return "错误：products_json 格式不正确，请传入合法的 JSON 字符串。"

    if not products:
        return "错误：候选商品列表为空。"

    # 评分权重：销量30%、利润30%、BSR20%、竞争度20%
    def score_product(p):
        sales_score = min(p.get("monthly_sales", 0) / 1000, 10)
        profit_score = min(p.get("profit_margin", 0) / 5, 10)
        bsr_score = max(10 - p.get("bsr", 9999) / 500, 0)
        comp_map = {"低": 10, "较低": 8, "中等": 5, "激烈": 2}
        comp_score = comp_map.get(p.get("competition", "中等"), 5)
        total = sales_score * 0.3 + profit_score * 0.3 + bsr_score * 0.2 + comp_score * 0.2
        return round(total, 2)

    scored = [(p, score_product(p)) for p in products]
    scored.sort(key=lambda x: x[1], reverse=True)

    lines = ["=" * 55]
    lines.append("        跨境电商亚马逊选品分析报告")
    lines.append("=" * 55)
    lines.append(f"候选商品数：{len(products)} 件\n")

    lines.append("┌─────────────────────────────────────────────────────┐")
    lines.append("│  评分矩阵（满分10分）                               │")
    lines.append("├────────────────┬──────┬──────┬──────┬──────┬────────┤")
    lines.append("│ 商品关键词     │ 销量 │ 利润 │ BSR  │ 竞争 │ 综合分 │")
    lines.append("├────────────────┼──────┼──────┼──────┼──────┼────────┤")
    for p, s in scored:
        keyword = p.get("keyword", "未知")[:10]
        lines.append(
            f"│ {keyword:<14} │ {min(p.get('monthly_sales',0)/1000,10):4.1f} │ "
            f"{min(p.get('profit_margin',0)/5,10):4.1f} │ "
            f"{max(10-p.get('bsr',9999)/500,0):4.1f} │ "
            f"{'高' if p.get('competition')=='激烈' else '低':^4} │ {s:6.2f} │"
        )
    lines.append("└────────────────┴──────┴──────┴──────┴──────┴────────┘")

    lines.append("\n【推荐结论】")
    best = scored[0][0]
    best_score = scored[0][1]
    lines.append(f"  首选商品：{best.get('keyword', '未知')}")
    lines.append(f"  综合评分：{best_score} / 10")
    lines.append(f"  推荐理由：月销量 {best.get('monthly_sales', 'N/A')} 件，"
                 f"利润率 {best.get('profit_margin', 'N/A')}%，"
                 f"BSR #{best.get('bsr', 'N/A')}，"
                 f"竞争程度{best.get('competition', '未知')}")

    lines.append("\n【风险提示】")
    if best.get("profit_margin", 0) < 30:
        lines.append("  ⚠️ 利润率低于 30%，建议压缩采购成本或适当提价")
    if best.get("bsr", 9999) > 1000:
        lines.append("  ⚠️ BSR 排名较高，市场热度有待验证，建议小批量测款")
    if best.get("competition") == "激烈":
        lines.append("  ⚠️ 竞争激烈，建议差异化包装或寻找细分关键词切入")
    lines.append("  ✅ 建议首批备货 200-500 件，观察 60 天数据后再决策")

    lines.append("\n" + "=" * 55)
    return "\n".join(lines)
