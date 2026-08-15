"""
app.py — Cold Mail Detector
Streamlit UI: paste one email (single mode) or many emails (batch mode),
Gemini classifies each as Cold Email vs Genuine Email.
"""

import streamlit as st
import pandas as pd
from gemini_helper import analyze_email, analyze_batch

st.set_page_config(page_title="Cold Mail Detector", page_icon="📧", layout="centered")

st.title("📧 Cold Mail Detector")
st.caption("Paste an email and Gemini will tell you if it's a cold outreach email or a genuine one.")

mode = st.radio("Mode", ["Single Email", "Batch (multiple emails)"], horizontal=True)

# ---------------- SINGLE EMAIL MODE ----------------
if mode == "Single Email":
    email_text = st.text_area("Paste the email content here", height=250, placeholder="Dear Sir/Madam,\n\nI hope this email finds you well...")

    if st.button("🔍 Analyze Email", type="primary"):
        if not email_text.strip():
            st.warning("Please paste an email first.")
        else:
            with st.spinner("Analyzing with Gemini..."):
                result = analyze_email(email_text)

            if "error" in result:
                st.error(result["error"])
            else:
                label = result["label"]
                confidence = result["confidence"]
                reasons = result.get("reasons", [])

                if label == "Cold Email":
                    st.error(f"🚨 **{label}** — {confidence}% confidence")
                else:
                    st.success(f"✅ **{label}** — {confidence}% confidence")

                st.progress(min(max(confidence, 0), 100) / 100)

                if reasons:
                    st.markdown("**Why:**")
                    for r in reasons:
                        st.markdown(f"- {r}")

# ---------------- BATCH MODE ----------------
else:
    st.write("Paste multiple emails, separated by a line containing only `---`")
    batch_text = st.text_area(
        "Emails (separated by ---)",
        height=300,
        placeholder="Email 1 content here...\n---\nEmail 2 content here...\n---\nEmail 3 content here...",
    )

    if st.button("🔍 Analyze All", type="primary"):
        emails = [e.strip() for e in batch_text.split("---") if e.strip()]
        if not emails:
            st.warning("Please paste at least one email.")
        else:
            with st.spinner(f"Analyzing {len(emails)} email(s) with Gemini..."):
                results = analyze_batch(emails)

            rows = []
            for i, (email, res) in enumerate(zip(emails, results), start=1):
                rows.append({
                    "Email #": i,
                    "Preview": email[:60] + ("..." if len(email) > 60 else ""),
                    "Label": res.get("label", "Error"),
                    "Confidence": res.get("confidence", 0),
                    "Reasons": "; ".join(res.get("reasons", [])) if "error" not in res else res["error"],
                })

            df = pd.DataFrame(rows)
            st.dataframe(df, use_container_width=True)

            csv = df.to_csv(index=False).encode("utf-8")
            st.download_button("⬇️ Download results as CSV", csv, "cold_mail_results.csv", "text/csv")

st.markdown("---")
st.caption("Built with Streamlit + Gemini API")
