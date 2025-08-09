import os, json, pandas as pd, streamlit as st

st.set_page_config(page_title="AI Wealth Advisor (Demo)", page_icon="💹")

# ---- API KEY ----
OPENAI_API_KEY = st.secrets.get("OPENAI_API_KEY", os.getenv("OPENAI_API_KEY", ""))
model = st.sidebar.selectbox("Model", ["gpt-4o-mini", "gpt-4o", "gpt-4.1-mini"], index=0)
temperature = st.sidebar.slider("Creativity", 0.0, 1.0, 0.2, 0.05)

st.title("💹 AI Wealth Advisor — Demo")
st.caption("Quick prototype for PM portfolio. Not financial advice.")

st.markdown("**1) Upload holdings CSV or use sample** *(Columns: asset_class, instrument, current_value, cost, risk_bucket)*")
uploaded = st.file_uploader("Upload CSV", type=["csv"])
if uploaded:
    df = pd.read_csv(uploaded)
else:
    df = pd.read_csv("sample_portfolio.csv")
st.dataframe(df, use_container_width=True)

# Compute current allocation by asset class
alloc = df.groupby("asset_class")["current_value"].sum().sort_values(ascending=False)
total = float(alloc.sum()) if len(alloc) else 0.0
st.metric("Total Portfolio (₹)", f"{total:,.0f}")
if len(alloc):
    st.bar_chart((alloc/alloc.sum()*100).round(2))

age = st.sidebar.number_input("Age", 18, 80, 31)
risk = st.sidebar.selectbox("Risk Profile", ["Conservative","Moderate","Aggressive"], index=1)
horizon = st.sidebar.slider("Time Horizon (years)", 1, 30, 5)
sip = st.sidebar.number_input("Monthly SIP (₹)", 0, 1000000, 25000)
goal = st.sidebar.text_input("Primary Goal", "Home down payment")
goal_amt = st.sidebar.number_input("Goal Amount (₹)", 0, 100000000, 2500000)

if st.button("🚀 Generate AI Plan", type="primary"):
    if not OPENAI_API_KEY:
        st.error("Missing OpenAI API key. Add it in Streamlit → Settings → Secrets as OPENAI_API_KEY.")
        st.stop()

    try:
        # Use responses API (openai>=1.0 style)
        from openai import OpenAI
        client = OpenAI(api_key=OPENAI_API_KEY)

        payload = {
            "investor": {
                "age": age, "risk": risk, "horizon_years": horizon,
                "monthly_sip_inr": sip, "goal": {"name": goal, "amount_inr": goal_amt}
            },
            "current_allocation_pct": ((alloc/alloc.sum()*100).round(2)).to_dict() if len(alloc) else {},
            "instructions": ("Return ONLY JSON with keys: short_summary, target_allocation, rebalancing_actions, "
                             "next_best_actions, risks. Make amounts reasonable for India.")
        }

        msg = [
            {"role":"system","content":"You are a cautious wealth advisor for Indian retail investors. Always add a disclaimer. Return only valid JSON."},
            {"role":"user","content": json.dumps(payload)}
        ]

        res = client.chat.completions.create(
            model=model,
            messages=msg,
            temperature=temperature,
            max_tokens=800
        )
        text = res.choices[0].message.content
        try:
            start, end = text.find("{"), text.rfind("}")
            result = json.loads(text[start:end+1]) if start!=-1 and end!=-1 else {"raw_text": text}
        except Exception:
            result = {"raw_text": text}

        st.subheader("AI Plan")
        if "raw_text" in result:
            st.warning("Response wasn't valid JSON; showing raw text.")
            st.write(result["raw_text"])
        else:
            st.markdown("**Summary**")
            st.write(result.get("short_summary",""))

            st.markdown("**Target Allocation (%)**")
            ta = result.get("target_allocation",{})
            if isinstance(ta, dict) and ta:
                st.dataframe(pd.DataFrame(list(ta.items()), columns=["asset_class","target_pct"]), use_container_width=True)

            st.markdown("**Rebalancing Actions**")
            for a in result.get("rebalancing_actions", []): st.write(f"- {a}")

            st.markdown("**Next Best Actions**")
            for a in result.get("next_best_actions", []): st.write(f"- {a}")

            st.markdown("**Risks & Disclaimers**")
            for r in result.get("risks", []): st.write(f"- {r}")

        st.caption("Demo only. Not investment advice.")
    except Exception as e:
        st.error(f"Error calling OpenAI: {e}")
