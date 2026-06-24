
import streamlit as st
import pandas as pd
import pickle
st.set_page_config(
    page_title="AI Loan Approval System",
    page_icon="🏦",
    layout="centered"
)

# Load model
model = pickle.load(open("model.pkl", "rb"))

st.markdown("<h1 style='text-align: center;'>🏦 AI Loan Approval System</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align: center; color: grey;'>Smart • Fast • Reliable Loan Decisions</p>", unsafe_allow_html=True)

# -------------------------
# Loan Type
# -------------------------
loan_type = st.selectbox("Select Loan Type",
    ["quick_cash", "personal", "business", "student", "home", "others"])
# -------------------------
# Common Inputs
# -------------------------
income = st.number_input("Monthly Income", min_value=0)
credit_score = st.number_input("Credit Score", 100, 900)
loan_amount = st.number_input("Loan Amount", min_value=0)

# EMI calculation (GLOBAL - works for all loan types)
months = st.number_input("Loan Duration (Months)", min_value=1)

if months > 0:
    emi = loan_amount / months

    st.subheader("💼 Loan Information")

    st.markdown(f"""
    <div style='background-color:orange;padding:12px;border-radius:10px'>
        <b>📊 Monthly EMI:</b> ₹{emi:.2f}
    </div>
    """, unsafe_allow_html=True)
    st.markdown("<br><br>", unsafe_allow_html=True)

else:
    emi = 0


st.info(f"""
Income: ₹{income}
Credit Score: {credit_score}
Loan Amount: ₹{loan_amount}
EMI: ₹{emi:.2f}
""")

st.markdown("<br>", unsafe_allow_html=True)
# -------------------------
# Student Loan
# -------------------------
if loan_type == "student":
    st.info("Co-applicant is REQUIRED")
    co_income = st.number_input("Co-applicant Income", min_value=0)
else:
    co_income = 0

# -------------------------
# Business Loan
# -------------------------
if loan_type == "business":
    business_years = st.number_input("Years in Business", min_value=0)
else:
    business_years = 0

# -------------------------
# Quick Loan - Guarantor
# -------------------------
guarantor = 0
g_income = 0
g_credit = 0

if loan_type == "quick_cash":

    fail = 0
    if income <= 20000:
        fail += 1
    if credit_score <= 450:
        fail += 1
    if emi >= 0.5 * income:
        fail += 1

    if fail >= 1:
        st.warning("⚠️ Weak profile → Guarantor needed")

        option = st.selectbox("Do you have guarantor?", ["No", "Yes"])
        guarantor = 1 if option == "Yes" else 0

        if guarantor:
            g_income = st.number_input("Guarantor Income", min_value=0)
            g_credit = st.number_input("Guarantor Credit Score", 300, 900)

# -------------------------
# Prediction
# -------------------------
if st.button("Check Loan Status"):

    # 📋 Summary
    st.subheader("📋 Loan Summary")
    st.info(f"""
    Income: ₹{income}
    Credit Score: {credit_score}
    Loan Amount: ₹{loan_amount}
    EMI: ₹{emi:.2f}
    """)

    # 🔥 STEP 1 (already added)
    score = 0

    if income >= 50000:
        score += 30
    elif income >= 30000:
        score += 20
    else:
        score += 10

    if credit_score >= 700:
        score += 40
    elif credit_score >= 600:
        score += 30
    elif credit_score >= 500:
        score += 20
    else:
        score += 10

    if emi < 0.3 * income:
        score += 30
    elif emi < 0.5 * income:
        score += 20
    else:
        score += 10

    # 🔥 STEP 2 → ADD HERE 👇
    st.subheader("📊 Risk Score")
    st.info(f"Score: {score}/100")

    # 🔥 STEP 3 → (level)
    if score >= 70:
        st.success("🟢 Low Risk Customer")
    elif score >= 40:
        st.warning("🟡 Medium Risk Customer")
    else:
        st.error("🔴 High Risk Customer")

    st.markdown("<br>", unsafe_allow_html=True)

    
    if loan_type == "quick_cash":

        # Strong
        if income >= 30000 and credit_score >= 550 and emi < 0.4 * income:
            st.success("✅ Approved (Strong Profile)")
            st.stop()

        # Normal
        elif income >= 30000 and credit_score >= 500 and emi < 0.5 * income:
            st.success("⚠️ Risky (Depends)")
            st.stop()

    # 🔥 Guarantor Override
    if loan_type == "quick_cash":
        fail = 0
        if income <= 20000:
            fail += 1
        if credit_score <= 450:
            fail += 1
        if emi >= 0.5 * income:
            fail += 1

        if fail >= 2:
            if guarantor == 1:
                if g_income > 30000 and g_credit > 500:
                    st.success("✅ Approved (Guarantor Override)")
                    st.stop()
                else:
                    st.error("❌ Rejected (Weak Guarantor)")
                    st.stop()
            else:
                st.error("❌ Rejected (No Guarantor)")
                st.stop()


    # 🔥 PERSONAL LOAN LOGIC
if loan_type == "personal":

    reasons = []

    # ✅ STRONG
    if income >= 50000 and credit_score >= 650 and emi < 0.4 * income:
        st.success("✅ Approved (Strong Profile)")

    # 👍 NORMAL
    elif income >= 35000 and credit_score >= 550 and emi < 0.5 * income:
        st.warning("⚠️ Risky (Average Profile)")

        if income < 50000:
            reasons.append("Moderate income")
        if credit_score < 650:
            reasons.append("Average credit score")

    # ❌ WEAK
    else:
        st.error("❌ Rejected (Weak Profile)")

        if income < 35000:
            reasons.append("Low income")
        if credit_score < 550:
            reasons.append("Low credit score")
        if emi >= 0.5 * income:
            reasons.append("High EMI")

    # 🔥 SHOW REASONS
    if reasons:
        st.warning("Reason: " + ", ".join(reasons))

    st.stop()

    # 🔥 BUSINESS LOAN LOGIC
if loan_type == "business":

    reasons = []

    # ✅ STRONG
    if income >= 60000 and credit_score >= 650 and business_years >= 3:
        st.success("✅ Approved (Strong Business Profile)")

    # 👍 NORMAL
    elif income >= 40000 and credit_score >= 550 and business_years >= 2:
        st.warning("⚠️ Risky (Moderate Business Profile)")

        if income < 60000:
            reasons.append("Moderate income")
        if credit_score < 650:
            reasons.append("Average credit score")
        if business_years < 3:
            reasons.append("Limited business experience")

    # ❌ WEAK
    else:
        st.error("❌ Rejected (Weak Business Profile)")

        if income < 40000:
            reasons.append("Low income")
        if credit_score < 550:
            reasons.append("Low credit score")
        if business_years < 2:
            reasons.append("Very low business experience")

    if reasons:
        st.warning("Reason: " + ", ".join(reasons))

    st.stop()


    # 🔥 STUDENT LOAN LOGIC
if loan_type == "student":

    reasons = []

    # ✅ STRONG
    if co_income >= 40000:
        st.success("✅ Approved (Strong Co-applicant Support)")

    # 👍 NORMAL
    elif co_income >= 25000:
        st.warning("⚠️ Risky (Average Co-applicant Support)")
        reasons.append("Moderate co-applicant income")

    # ❌ WEAK
    else:
        st.error("❌ Rejected (Weak Co-applicant Support)")
        reasons.append("Low co-applicant income")

    if reasons:
        st.warning("Reason: " + ", ".join(reasons))

    st.stop()


    # 🔥 HOME LOAN LOGIC
if loan_type == "home":

    reasons = []

    yearly_income = income * 12

    # ✅ STRONG
    if income >= 100000 and credit_score >= 700 and loan_amount <= 5 * yearly_income:
        st.success("✅ Approved (Strong Home Loan Profile)")

    # 👍 NORMAL
    elif income >= 60000 and credit_score >= 650 and loan_amount <= 6 * yearly_income:
        st.warning("⚠️ Risky (Moderate Home Loan Profile)")

        if income < 100000:
            reasons.append("Moderate income")
        if credit_score < 700:
            reasons.append("Average credit score")

    # ❌ WEAK
    else:
        st.error("❌ Rejected (Weak Home Loan Profile)")

        if income < 60000:
            reasons.append("Low income")
        if credit_score < 650:
            reasons.append("Low credit score")
        if loan_amount > 6 * yearly_income:
            reasons.append("Loan too high")

    if reasons:
        st.warning("Reason: " + ", ".join(reasons))

    st.stop()


    # 🔥 OTHERS LOAN LOGIC
if loan_type == "others":

    reasons = []

    # ✅ STRONG
    if income >= 40000 and credit_score >= 600:
        st.success("✅ Approved (Good Profile)")

    # 👍 NORMAL
    elif income >= 25000 and credit_score >= 500:
        st.warning("⚠️ Risky (Average Profile)")

        if income < 40000:
            reasons.append("Moderate income")
        if credit_score < 600:
            reasons.append("Average credit score")

    # ❌ WEAK
    else:
        st.error("❌ Rejected (Weak Profile)")

        if income < 25000:
            reasons.append("Low income")
        if credit_score < 500:
            reasons.append("Low credit score")

    if reasons:
        st.warning("Reason: " + ", ".join(reasons))

    st.stop()


    # -------------------------
    # ML Prediction
    # -------------------------
    input_dict = {
        "income": income,
        "credit_score": credit_score,
        "loan_amount": loan_amount,
        "emi": emi,
        "co_income": co_income,
        "business_years": business_years,
        "guarantor": guarantor,
        "g_income": g_income,
        "g_credit": g_credit
    }

    for lt in ["quick_cash", "personal", "business", "student", "home", "others"]:
        input_dict[f"loan_type_{lt}"] = 1 if loan_type == lt else 0

    df = pd.DataFrame([input_dict])

    model_columns = model.feature_names_in_
    for col in model_columns:
        if col not in df.columns:
            df[col] = 0

    df = df[model_columns]

    result = model.predict(df)[0]
    proba = model.predict_proba(df)[0]
    confidence = max(proba) * 100

    # 🔥 FIX (use result itself, no pred)
    if result == 1:
        result = "Approved"
    else:
        result = "Rejected"

    # -------------------------
    # 🔥 Reason Logic
    # -------------------------
    reasons = []

    if loan_type == "quick_cash":
        if income <= 20000:
            reasons.append("Low income")
        if credit_score <= 450:
            reasons.append("Low credit score")
        if emi >= 0.5 * income:
            reasons.append("High EMI")

    elif loan_type == "personal":
        if income <= 40000:
            reasons.append("Low income")
        if credit_score <= 550:
            reasons.append("Low credit score")
        if emi >= 0.4 * income:
            reasons.append("High EMI")

    elif loan_type == "business":
        if income <= 60000:
            reasons.append("Low income")
        if credit_score <= 600:
            reasons.append("Low credit score")
        if business_years < 2:
            reasons.append("Low business experience")

    elif loan_type == "student":
        if co_income <= 30000:
            reasons.append("Low co-applicant income")

    elif loan_type == "home":
        if income <= 100000:
            reasons.append("Low income")
        if credit_score <= 700:
            reasons.append("Low credit score")
        if loan_amount >= 5 * (income * 12):
            reasons.append("Loan too high")
        if emi >= 0.35 * income:
            reasons.append("High EMI")

    else:
        if income <= 30000:
            reasons.append("Low income")
        if credit_score <= 500:
            reasons.append("Low credit score")
        if emi >= 0.45 * income:
            reasons.append("High EMI")

    # -------------------------
    # Show Result
    # -------------------------
    if result == "Approved":
        st.markdown(f"""
        <div style='background-color:#d4edda;padding:15px;border-radius:10px'>
            <h3 style='color:green;'>✅ Approved</h3>
            <p><b>Confidence:</b> {confidence:.2f}%</p>
        </div>
        """, unsafe_allow_html=True)

    elif result == "Risky":
        st.markdown(f"""
        <div style='background-color:#fff3cd;padding:15px;border-radius:10px'>
            <h3 style='color:orange;'>⚠️ Risky</h3>
            <p><b>Confidence:</b> {confidence:.2f}%</p>
        </div>
        """, unsafe_allow_html=True)

    else:
        st.markdown(f"""
        <div style='background-color:#f8d7da;padding:15px;border-radius:10px'>
            <h3 style='color:red;'>❌ Rejected</h3>
            <p><b>Confidence:</b> {confidence:.2f}%</p>
        </div>
        """, unsafe_allow_html=True)

    if reasons and result != "Approved":
        st.warning("Reason: " + ", ".join(reasons))