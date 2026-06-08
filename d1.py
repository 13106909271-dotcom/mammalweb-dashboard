"""
MammalWeb Contribution Dashboard - 原型 (假数据版本)
======================================================
界面原型，目前用假数据。
等界面满意后，把 get_*() 函数里的假数据换成真实 SQL 查询即可。

运行方式：
    streamlit run app.py
"""

import streamlit as st
import pandas as pd

# ----------------------------------------------------------------------
# 页面设置
# ----------------------------------------------------------------------
st.set_page_config(page_title="MammalWeb Wrapped", page_icon="🦊", layout="centered")

# ----------------------------------------------------------------------
# 当前用户 (之后从登录信息或下拉框获取)
# ----------------------------------------------------------------------
PERSON_ID = 181
USER_NAME = "Junxi"   # 之后可从数据库取真实名字


# ======================================================================
# 数据层 —— 现在返回假数据
# 之后把每个函数体换成真实的 SQL 查询
# ======================================================================

def get_role(person_id):
    """
    判断用户角色。
    真实逻辑:
      spotter: SELECT COUNT(*) FROM Animal WHERE person_id = ?  > 0
      trapper: SELECT COUNT(DISTINCT sequence_id) FROM Photo WHERE person_id = ? AND status != 20  > 0
    """
    is_spotter = True
    is_trapper = True
    return is_spotter, is_trapper


# ---------- Spotter 相关 ----------

def get_sequences_classified(person_id):
    # SELECT COUNT(DISTINCT P.sequence_id) FROM Animal A
    # LEFT JOIN Photo P USING(photo_id)
    # WHERE A.person_id = ? AND A.species != 97
    return 1247

def get_distinct_species(person_id):
    # SELECT COUNT(DISTINCT A.species) FROM Animal A
    # WHERE A.person_id = ? AND A.species NOT IN (86,87,95,96,97,2049)
    return 14

def get_longest_streak(person_id):
    # 窗口函数算最长连续天数 -> (开始, 结束, 天数)
    return ("2025-06-02", "2025-06-18", 17)

def get_spotter_percentile(person_id):
    # 百分位排名 -> (photo_count, user_rank, percentile)
    return (3402, 23, 96.5)

def get_top_species_spotter(person_id):
    # 最常识别物种 Top 3 -> [(物种名, 次数), ...]
    return [("Red Fox", 312), ("Roe Deer", 240), ("Grey Squirrel", 188)]

def get_active_days(person_id):
    # 今年活跃天数 (Spotter 专属指标):
    # SELECT COUNT(DISTINCT DATE(timestamp)) FROM Animal WHERE person_id = ?
    return 47

def get_first_contribution(person_id):
    # 首次参与时间 (对 Spotter 和 Trapper 都成立):
    # SELECT LEAST(
    #   IFNULL((SELECT MIN(timestamp) FROM Animal WHERE person_id = ?), '9999-12-31'),
    #   IFNULL((SELECT MIN(timestamp) FROM Photo  WHERE person_id = ?), '9999-12-31')
    # ) AS first_contribution
    # 返回 (首次日期字符串, 距今天数)
    return ("2015-05-22", 4027)

def get_monthly_spotter(person_id):
    # 月度分类数 (需自己写 SQL, Phil 没给):
    # SELECT MONTH(timestamp) m, COUNT(*) FROM Animal
    # WHERE person_id = ? GROUP BY MONTH(timestamp)
    return [45, 60, 88, 120, 156, 210, 180, 95, 70, 110, 75, 38]


# ---------- Trapper 相关 ----------

def get_sequences_uploaded(person_id):
    # SELECT COUNT(DISTINCT P.sequence_id) FROM Photo P
    # WHERE P.person_id = ? AND P.status != 20
    return 856

def get_top_species_trapper(person_id):
    # 相机拍到并被识别的 Top 3 -> [(物种名, 序列数), ...]
    return [("Badger", 142), ("Red Fox", 98), ("Hedgehog", 51)]

def get_trapper_sites(person_id):
    # 覆盖的地点数 (需自己写 SQL):
    # SELECT COUNT(DISTINCT site_id) FROM Upload WHERE person_id = ?
    return 6

def get_trapper_effort_days(person_id):
    # 相机部署总天数 / 采样努力 (需自己写 SQL):
    # SUM(DATEDIFF(collection_date, deployment_date)) FROM Upload WHERE person_id = ?
    return 284

def get_monthly_trapper(person_id):
    # 月度上传数 (需自己写 SQL):
    # SELECT MONTH(timestamp) m, COUNT(*) FROM Photo
    # WHERE person_id = ? GROUP BY MONTH(timestamp)
    return [30, 42, 70, 95, 110, 140, 120, 60, 48, 80, 40, 21]

def get_trapper_locations(person_id):
    # 相机点经纬度 (需自己写 SQL):
    # SELECT latitude, longitude FROM Site S
    # JOIN Upload U USING(site_id) WHERE U.person_id = ?
    # Durham 周边假坐标
    return pd.DataFrame({
        "lat": [54.7761, 54.7689, 54.7812, 54.7723, 54.7855, 54.7701],
        "lon": [-1.5733, -1.5821, -1.5688, -1.5902, -1.5650, -1.5780],
    })


MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
          "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


# ---------- 徽章系统 (实时累计, 不限年份) ----------

def get_lifetime_stats(person_id, is_spotter, is_trapper):
    """
    徽章用的是【历史累计】数据 (不加年份筛选)，区别于下面的【今年】数据。
    真实 SQL (去掉 WHERE YEAR(...) 即为累计):
      total_classifications:
        SELECT COUNT(*) FROM Animal WHERE person_id = ? AND species NOT IN (86,87,95,96,97,2049)
      total_species:
        SELECT COUNT(DISTINCT species) FROM Animal WHERE person_id = ? AND species NOT IN (...)
      total_uploaded:
        SELECT COUNT(DISTINCT sequence_id) FROM Photo WHERE person_id = ? AND status != 20
      best_streak: 历史最长连续天数 (窗口函数, 同 Phil 给的 streak 查询但不限年份)
      trapper_sites:   SELECT COUNT(DISTINCT site_id) FROM Upload WHERE person_id = ?
      trapper_days:    SUM(DATEDIFF(collection_date, deployment_date)) FROM Upload WHERE person_id = ?
      trapper_species: 相机拍到并被识别的不同物种数
        SELECT COUNT(DISTINCT A.species) FROM Photo P JOIN Animal A USING(photo_id)
        WHERE P.person_id = ? AND A.species NOT IN (86,87,95,96,97,2049)
    """
    return {
        "classifications": 3402,   # 历史累计分类数
        "species": 21,             # 历史累计物种数 (Spotter)
        "uploaded": 1180,          # 历史累计上传序列数
        "best_streak": 17,         # 历史最长连续天数
        "days_member": 4027,       # 加入天数 (来自 get_first_contribution)
        "active_days_total": 156,   # 历史累计活跃天数 (有活动的不同日期数)
                                    # SELECT COUNT(DISTINCT DATE(timestamp)) FROM Animal WHERE person_id=?
                                    # (Trapper 可 UNION Photo 的日期)
        "trapper_sites": 9,        # 累计部署地点数
        "trapper_days": 612,       # 累计 camera-days
        "trapper_species": 14,     # 相机拍到的不同物种数
        "confident_classification":2709
    }

def make_badge(emoji, category, value, base, step, unit, desc=""):
    """
    无上限徽章: 门槛从 base 开始，之后每隔 step 递增一级，无限延伸。
    例如 base=10, step=30 -> 门槛 10, 40, 70, 100, ...
    等级 = 你当前跨过了几个门槛 (Level 1, 2, 3 ...)，到哪算哪，没有上限。
    保留进度条: 显示距离下一级还差多少。
    desc: 鼠标悬停时显示的简介。
    """
    # 算当前等级: 跨过了几个门槛
    if value < base:
        level = 0
        current_threshold = 0
        next_threshold = base
    else:
        # 跨过 base 之后，每 step 一级
        level = 1 + (value - base) // step
        current_threshold = base + (level - 1) * step
        next_threshold = current_threshold + step

    # 进度: 从当前门槛到下一门槛之间走了多少
    progress = (value - current_threshold) /step
    remaining = next_threshold - value

    if level == 0:
        label = "Not yet earned"
        unlocked = False
    else:
        label = f"Level {level}"
        unlocked = True

    progress_text = f"{remaining:,} more {unit} to Level {level + 1}"

    return {
        "emoji": emoji,
        "category": category,
        "label": label,
        "value": value,
        "unit": unit,
        "unlocked": unlocked,
        "progress": progress,
        "progress_text": progress_text,
        "desc": desc,
    }



def compute_badges(stats, is_spotter, is_trapper):
    """
    返回徽章列表。无上限模式: 每个徽章给 (起始门槛 base, 间隔 step)，
    等级自动无限递增，到哪算哪。
    make_badge 参数: (emoji, 类别, 当前值, base, step, 单位)
    """
    badges = []
    # --- Spotter 徽章 ---
    if is_spotter:
        badges.append(make_badge("🔍", "Classifier", stats["classifications"],
                                 100, 250, "classifications",
                                 desc="Total number of images you've classified as a Spotter."))
        badges.append(make_badge("🦊", "Species Hunter", stats["species"],
                                 5, 5, "species",
                                 desc="How many different species you've identified."))
        badges.append(make_badge("🔥", "Streak", stats["best_streak"],
                                 7, 7, "day streak",
                                 desc="Your longest run of consecutive active days."))
        badges.append(make_badge("🎯", "Correct Classification", stats["confident_classification"],
                                 30, 100, "correct classifications",
                                 desc="Total number of images you've correctly classified as a Spotter"))

    # --- Trapper 徽章 ---
    if is_trapper:
        badges.append(make_badge("📷", "Trapper", stats["uploaded"],
                                 100, 250, "sequences",
                                 desc="Total sequences captured and uploaded by your cameras."))
        badges.append(make_badge("📍", "Sites Covered", stats["trapper_sites"],
                                 5, 5, "sites",
                                 desc="Number of distinct camera sites you've deployed."))
        badges.append(make_badge("⏱️", "Camera Effort", stats["trapper_days"],
                                 100, 100, "camera-days",
                                 desc="Total days your cameras have spent recording in the field."))
        badges.append(make_badge("🦡", "Wildlife Magnet", stats["trapper_species"],
                                 10, 10, "species captured",
                                 desc="How many different species your cameras have captured."))

    return badges





# ======================================================================
# 界面层
# ======================================================================
def section_title(text):
    st.markdown(f"""
    <div style="border-left: 4px solid #FFA751; padding-left: 12px; margin-bottom: 8px;">
        <span style="font-size: 25px; font-weight: bold; color: #FFA751;">{text}</span>
    </div>
    """, unsafe_allow_html=True)



def divider():
    st.markdown("<br>", unsafe_allow_html=True)

is_spotter, is_trapper = get_role(PERSON_ID)

# ---------- 顶部欢迎 ----------
st.title("🦊 Your MammalWeb Year")
st.markdown(f"### Hey there {USER_NAME},")
st.markdown("#### Another year of wildlife all wrapped up. Let's take a look.")

# 顶部共用总览：首次参与时长 (对 Spotter 和 Trapper 都成立)
first_date, days_since = get_first_contribution(PERSON_ID)
first_year = first_date[:4]
years_since = days_since / 365.25
st.markdown(f"## You've been part of MammalWeb for **{years_since:.1f} years** — "
            f"since {first_year}. 🌍")
st.markdown(f"That's {days_since:,} days since your very first contribution.")

# 双重身份总览
if is_spotter and is_trapper:
    st.info("🌟 You're both a **Spotter** and a **Trapper** this year — "
            "spotting wildlife *and* running cameras.  \nFrom front stage to behind the scenes-double the impact!")
elif is_spotter:
    st.info("🔍 You've been a **Spotter** this year — classifying wildlife footage.")
elif is_trapper:
    st.info("🎥 You've been a **Trapper** this year — running camera traps in the field.")

divider()

# ======================================================================
# 徽章区 (实时累计, 卡片网格 —— 视觉上区别于下面的纵向数据叙述)
# ======================================================================
st.subheader("🏅 Your Badges")
st.markdown("Earned over your whole journey — they're yours to keep.")

stats = get_lifetime_stats(PERSON_ID, is_spotter, is_trapper)
badges = compute_badges(stats, is_spotter, is_trapper)

# 卡片样式
BADGE_CSS = """
<style>
.badge-card {
    text-align: center;
    color: #e8e8e8;
    margin-bottom: 28px;
}
.badge-disc {
    background: linear-gradient(135deg, #FFE259 0%, #FFA751 100%);
    border-radius: 50%;
    width: 96px;
    height: 96px;
    margin: 0 auto 10px;
    display: flex;
    align-items: center;
    justify-content: center;
    box-shadow: 0 4px 12px rgba(0,0,0,0.25);
}
.badge-emoji { font-size: 44px; line-height: 1; }
.badge-cat   { font-weight: 700; font-size: 14px; text-transform: uppercase; letter-spacing: 0.5px; }
.badge-label { font-size: 13px; margin: 2px 0; opacity: 0.85; }
.badge-bar-bg { background: rgba(255,255,255,0.15); border-radius: 6px; height: 6px; width: 70%; margin: 8px auto 0; overflow: hidden; }
.badge-bar-fill { background: #FFA751; height: 6px; border-radius: 6px; }
.badge-prog  { font-size: 11px; margin-top: 6px; opacity: 0.7; }
</style>
"""
st.markdown(BADGE_CSS, unsafe_allow_html=True)

# 每行 3 个卡片
cols_per_row = 3
for i in range(0, len(badges), cols_per_row):
    row = badges[i:i + cols_per_row]
    cols = st.columns(cols_per_row)
    for col, b in zip(cols, row):
        pct = int(b["progress"] * 100)
        tooltip = f"{b['desc']}  (Currently: {b['value']:,} {b['unit']})"
        card_html = f"""
        <div class="badge-card" title="{tooltip}">
            <div class="badge-disc"><div class="badge-emoji">{b['emoji']}</div></div>
            <div class="badge-cat">{b['category']}</div>
            <div class="badge-label">{b['label']}</div>
            <div class="badge-bar-bg"><div class="badge-bar-fill" style="width:{pct}%"></div></div>
            <div class="badge-prog">{b['progress_text']}</div>
        </div>
        """
        col.markdown(card_html, unsafe_allow_html=True)

divider()

# ======================================================================
# SPOTTER 部分
# ======================================================================
if is_spotter:
    st.title("🔍 As a Spotter")

    active_days = get_active_days(PERSON_ID)
    section_title("Active days this year")
    st.markdown(f"# {active_days}")
    st.markdown(f"#### You showed up on **{active_days} days** this year to classify "
                f"wildlife footage. That's real dedication!")
    divider()

    seqs = get_sequences_classified(PERSON_ID)
    section_title("Sequences classified")
    st.markdown(f"# {seqs}")
    st.markdown(f"#### You classified **{seqs:,} sequences** of footage this year. "
                f"That's a lot of careful looking!")
    divider()

    species = get_distinct_species(PERSON_ID)
    section_title("Different species identified")
    st.markdown(f"# {species}")
    st.markdown(f"#### You spotted **{species} different species** — "
                f"from the common to the rare.")
    divider()

    start, end, length = get_longest_streak(PERSON_ID)
    section_title("Longest daily streak")
    st.markdown(f"# {length} days")
    st.markdown(f"#### Your longest streak ran **{length} days in a row** "
                f"({start} -> {end}). Dedication!")
    divider()

    photo_count, rank, percentile = get_spotter_percentile(PERSON_ID)
    section_title("Spotter ranking")
    st.markdown(f"### Top {100 - percentile:.1f}%")
    st.markdown(f"#### With **{photo_count:,} classifications**, you're in the "
                f"**top {100 - percentile:.1f}%** of all spotters — "
                f"ranked #{rank} overall. 🏆")
    divider()

    # 月度活跃柱状图
    section_title("Your year, month by month")
    monthly_s = get_monthly_spotter(PERSON_ID)
    df_s = pd.DataFrame({"classifications": monthly_s}, index=MONTHS)
    st.bar_chart(df_s)
    busiest = MONTHS[monthly_s.index(max(monthly_s))]
    st.markdown(f"#### **{busiest}** was your busiest month — you were on fire! 🔥")
    divider()

    section_title("Your top species")
    top = get_top_species_spotter(PERSON_ID)
    for i, (name, count) in enumerate(top, 1):
        st.markdown(f"#### **{i}. {name}** — {count} classifications")
    st.markdown(f"#### Looks like **{top[0][0]}** is your specialty this year!")
    divider()

# ======================================================================
# TRAPPER 部分
# ======================================================================
if is_trapper:
    st.title("🎥 As a Trapper")

    uploaded = get_sequences_uploaded(PERSON_ID)
    section_title("Sequences uploaded")
    st.markdown(f"# {uploaded:,}")
    st.markdown(f"#### Your cameras captured **{uploaded:,} sequences** this year. "
                f"Every one helps build the bigger picture.")
    divider()

    # 覆盖地点 + 采样努力 并排
    col1, col2 = st.columns(2)
    sites = get_trapper_sites(PERSON_ID)
    effort = get_trapper_effort_days(PERSON_ID)
    with col1:
        section_title("Camera sites")
        st.markdown(f"# {sites}")
    with col2:
        section_title("Total camera-days")
        st.markdown(f"# {effort:,}")
    st.markdown(f"#### You ran cameras across **{sites} sites** for a combined "
                f"**{effort:,} camera-days** of monitoring. That's real "
                f"sampling effort behind the science.")
    divider()
    # 相机分布地图
    section_title("Where your cameras were")
    locs = get_trapper_locations(PERSON_ID)
    st.map(locs)
    st.markdown(f"#### Your **{sites} cameras** quietly watched these corners "
                f"of the landscape all year. 🌲")
    divider()

    # 月度上传柱状图
    section_title("Uploads, month by month")
    monthly_t = get_monthly_trapper(PERSON_ID)
    df_t = pd.DataFrame({"uploads": monthly_t}, index=MONTHS)
    st.bar_chart(df_t)
    busiest_t = MONTHS[monthly_t.index(max(monthly_t))]
    st.markdown(f"#### **{busiest_t}** brought in the most footage from your cameras.")
    divider()

    # 相机拍到的物种
    section_title("What your cameras caught")
    top_t = get_top_species_trapper(PERSON_ID)
    for i, (name, count) in enumerate(top_t, 1):
        st.markdown(f"#### **{i}. {name}** — {count} sequences")
    st.markdown(f"#### Your cameras are a real hotspot for **{top_t[0][0]}s**!")
    divider()

# ---------- 结尾 ----------
st.markdown("---")
st.markdown("### Thanks for being part of MammalWeb 🐾")
st.caption("Prototype dashboard · data shown is placeholder")