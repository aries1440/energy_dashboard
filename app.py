import json
import os
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="에너지 섹터 데일리 보드", page_icon="⚡", layout="wide")
st.title("⚡ 에너지 섹터 투자 정보 & AI 분석 게시판")

DATA_PATH = "data/energy_report.json"

if not os.path.exists(DATA_PATH):
    st.warning("아직 수집된 데이터가 없습니다.")
    st.info(
        "GitHub 저장소 상단 [Actions] 탭 → [Daily EIA Energy Update] → "
        "[Run workflow] 버튼을 눌러 첫 데이터를 생성해 주세요. (약 1분 소요)"
    )
    st.stop()

with open(DATA_PATH, "r", encoding="utf-8") as f:
    db = json.load(f)

wti_df = pd.DataFrame(db["wti"])
stk_df = pd.DataFrame(db["stocks"])

# 1. 상단 핵심 지표 카드
col1, col2, col3 = st.columns(3)
wti_delta = wti_df.iloc[-1]["value"] - wti_df.iloc[-2]["value"]
stk_delta = stk_df.iloc[-1]["value"] - stk_df.iloc[-2]["value"]

col1.metric("WTI 현물 유가", f"${wti_df.iloc[-1]['value']:.2f}", f"{wti_delta:+.2f}")
col2.metric("미국 원유 재고 (천 배럴)", f"{stk_df.iloc[-1]['value']:,.0f}", f"{stk_delta:+,.0f}")
col3.metric("최근 업데이트", db.get("updated_at", "-"))

# 2. 인터랙티브 그래프 2종
tab1, tab2 = st.tabs(["📈 WTI 유가 추이 (60일)", "🛢️ 주간 원유 재고 추이 (26주)"])
with tab1:
    fig1 = px.line(
        wti_df,
        x="date",
        y="value",
        markers=True,
        labels={"date": "날짜", "value": "USD / 배럴"},
    )
    fig1.update_layout(hovermode="x unified")
    st.plotly_chart(fig1, use_container_width=True)

with tab2:
    fig2 = px.bar(
        stk_df,
        x="date",
        y="value",
        labels={"date": "발표일", "value": "천 배럴"},
    )
    fig2.update_layout(hovermode="x unified")
    st.plotly_chart(fig2, use_container_width=True)

# 3. 날짜별 AI 분석 게시판
st.divider()
st.subheader("📝 날짜별 AI 에너지 브리핑 게시판")

posts = db.get("posts", [])
if not posts:
    st.info("표시할 브리핑 글이 없습니다.")
else:
    for idx, post in enumerate(posts):
        header = (
            f"📅 {post['date']} | "
            f"WTI ${post['wti_price']:.2f} | "
            f"원유 재고 {post['stock_level']:,.0f}천 배럴"
        )
        with st.expander(header, expanded=(idx == 0)):
            st.markdown(post["analysis"])
