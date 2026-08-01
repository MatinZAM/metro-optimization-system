"""
Interactive Web App for Metro Network Operation System.
Uses Streamlit to bind all modules together.
"""
import streamlit as st
import pandas as pd
import plotly.express as px
from lp_solver import MetroLPSolver
from genetic_algo import MaintenanceGA
from chatbot import MetroChatbot

# Page Configuration
st.set_page_config(page_title="سیستم بهره‌برداری مترو شهری", layout="wide")

# ================= CUSTOM CSS FOR RTL & CENTER ALIGNMENT =================
st.markdown("""
<style>
/* جهت‌گیری کلی راست به چپ برای علائم نگارشی فارسی */
.stApp {
    direction: rtl;
}

/* وسط‌چین کردن تمام متون، تیترها و پاراگراف‌ها */
p, h1, h2, h3, h4, h5, h6, span, label {
    text-align: center !important;
}

/* وسط‌چین کردن تب‌های اصلی (منوی بالای صفحه) */
.stTabs [data-baseweb="tab-list"] {
    justify-content: center;
}

/* وسط‌چین کردن دکمه‌ها */
div[data-testid="stButton"] {
    display: flex;
    justify-content: center;
}

/* وسط‌چین کردن کادرهای نمایش نتیجه (Metric) */
[data-testid="stMetric"] {
    text-align: center;
    align-items: center;
    justify-content: center;
}
[data-testid="stMetricValue"], [data-testid="stMetricLabel"] {
    text-align: center !important;
}

/* استایل‌دهی به ورودی‌ها برای قرینگی بهتر */
.stNumberInput input, .stTextInput input, .stTextArea textarea {
    text-align: center !important;
}
</style>
""", unsafe_allow_html=True)
# =========================================================================

st.title("🚇 سیستم هوشمند بهره‌برداری شبکه مترو")
st.markdown("---")

# Initialize Session States
if 'lp_res' not in st.session_state:
    st.session_state.lp_res = None
if 'ga_res' not in st.session_state:
    st.session_state.ga_res = None

# UI Tabs
tab_lp, tab_ga, tab_ai = st.tabs(["📊 برنامه‌ریزی خطی (اعزام)", "🧬 الگوریتم ژنتیک (تعمیرات)", "🤖 دستیار هوشمند"])

# ================= TAB 1: LP Solver =================
with tab_lp:
    st.header("بهینه‌سازی فرکانس اعزام قطارها (LP/MILP)")
    
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("پارامترهای تقاضا و ناوگان")
        train_capacity = st.number_input("ظرفیت هر قطار", value=1000, step=100)
        demand_peak = st.number_input("تقاضای ساعت اوج (نفر در ساعت)", value=15000, step=500)
        demand_offpeak = st.number_input("تقاضای ساعت غیر اوج (نفر در ساعت)", value=4000, step=500)
        
    with col2:
        st.subheader("پارامترهای عملیاتی")
        min_f = st.number_input("حداقل اعزام (قطار در ساعت)", value=2, step=1)
        max_f = st.number_input("حداکثر اعزام (قطار در ساعت)", value=20, step=1)
        cost_peak = st.number_input("هزینه انرژی ساعت اوج", value=150.0, step=10.0)
        cost_offpeak = st.number_input("هزینه انرژی ساعت غیر اوج", value=100.0, step=10.0)

    st.markdown("<br>", unsafe_allow_html=True)
    if st.button("🚀 اجرای بهینه‌سازی LP", type="primary"):
        solver = MetroLPSolver(capacity=train_capacity)
        solver.build_model(demand_peak, demand_offpeak, cost_peak, cost_offpeak, min_f, max_f)
        st.session_state.lp_res = solver.solve()
        
        if st.session_state.lp_res["status"] == "Optimal":
            st.success(f"بهینه‌سازی با موفقیت انجام شد! حداقل هزینه: {st.session_state.lp_res['total_cost']}")
            
            res_cols = st.columns(2)
            res_cols[0].metric("فرکانس پیشنهادی (اوج)", f"{st.session_state.lp_res['freq_peak']:.2f} قطار/ساعت")
            res_cols[1].metric("فرکانس پیشنهادی (غیر اوج)", f"{st.session_state.lp_res['freq_offpeak']:.2f} قطار/ساعت")
            
            st.info(f"**ارزش سایه‌ای تقاضای اوج (Shadow Price):** {st.session_state.lp_res['shadow_prices']['peak_demand_shadow_price']:.4f}\n\n"
                    f"(این عدد نشان می‌دهد افزایش ۱ مسافر در ساعت اوج، چه میزان هزینه انرژی را افزایش می‌دهد.)")
        else:
            st.error("مسئله جواب بهینه ندارد. لطفاً قیود را بررسی کنید.")

# ================= TAB 2: Genetic Algorithm =================
with tab_ga:
    st.header("زمان‌بندی تعمیرات پیشگیرانه (NP-Hard)")
    
    col3, col4 = st.columns(2)
    with col3:
        num_trains = st.slider("تعداد کل واگن‌ها/قطارها", min_value=10, max_value=200, value=50)
        days = st.slider("افق زمانی برنامه‌ریزی (روز)", min_value=7, max_value=30, value=7)
    with col4:
        max_pm = st.slider("ظرفیت روزانه تعمیرگاه", min_value=1, max_value=20, value=8)
        generations = st.number_input("تعداد نسل‌ها (Generations)", value=100, step=10)

    st.markdown("<br>", unsafe_allow_html=True)
    if st.button("🧬 اجرای الگوریتم ژنتیک"):
        with st.spinner("در حال تکامل کروموزوم‌ها..."):
            ga = MaintenanceGA(num_trains=num_trains, days=days, max_pm_per_day=max_pm, generations=generations)
            st.session_state.ga_res = ga.run()
            
            if st.session_state.ga_res["is_feasible"]:
                st.success("زمان‌بندی بدون تداخل و عبور از ظرفیت ایجاد شد!")
            else:
                st.warning("ظرفیت تعمیرگاه پاسخگو نیست. برخی روزها از حد مجاز عبور کردند.")
                
            # Plot Daily Distribution
            dist_data = st.session_state.ga_res["daily_distribution"]
            df_dist = pd.DataFrame(list(dist_data.items()), columns=['روز', 'تعداد قطار'])
            fig_bar = px.bar(df_dist, x='روز', y='تعداد قطار', title='توزیع روزانه قطارها در تعمیرگاه', color='تعداد قطار')
            st.plotly_chart(fig_bar, width="stretch")
            
            # Plot Fitness History
            df_fit = pd.DataFrame({"نسل": range(generations), "برازش (Fitness)": st.session_state.ga_res["fitness_history"]})
            fig_line = px.line(df_fit, x='نسل', y='برازش (Fitness)', title='روند همگرایی الگوریتم ژنتیک')
            st.plotly_chart(fig_line, width="stretch")

# ================= TAB 3: AI Chatbot =================
with tab_ai:
    st.header("دستیار هوشمند مدیریتی (Infron API)")
    st.markdown("با وارد کردن کلید API سایت Infron می‌توانید تحلیل‌های تخصصی از نتایج استخراج کنید.")
    
    api_key = st.text_input("Infron API Key", type="password")
    
    # Add Network config for Proxy/VPN routing
    st.markdown("---")
    st.markdown("**تنظیمات شبکه (رفع ارور 403):**")
    st.info("از آنجایی که پایتون از فیلترشکن سیستم عبور نمی‌کند، در صورت استفاده از V2ray یا Clash، پورت آن‌ها را در اینجا تأیید کنید تا پایتون به آن‌ها متصل شود.")
    use_proxy = st.checkbox("استفاده از پروکسی محلی (تونل کردن پایتون)", value=True)
    proxy_url = st.text_input("آدرس پروکسی (V2rayN=10808, Clash=7890)", value="http://127.0.0.1:10808", disabled=not use_proxy)
    st.markdown("---")
    
    user_q = st.text_area("سوال خود را از دستیار هوشمند بپرسید:", 
                          value="بر اساس نتایج به دست آمده از ارزش سایه‌ای برنامه‌ریزی خطی و نمودار توزیع الگوریتم ژنتیک، چه پیشنهادات مدیریتی برای کاهش هزینه‌ها در ماه آینده دارید؟")
    
    st.markdown("<br>", unsafe_allow_html=True)
    if st.button("💡 تحلیل هوشمند"):
        if not api_key:
            st.error("لطفا کلید API را وارد کنید.")
        elif not st.session_state.lp_res or not st.session_state.ga_res:
            st.warning("ابتدا ماژول‌های LP و GA را اجرا کنید تا نتایج برای تحلیل آماده باشند.")
        else:
            with st.spinner("هوش مصنوعی در حال تحلیل سیستم..."):
                import os
                if use_proxy and proxy_url:
                    os.environ["HTTP_PROXY"] = proxy_url
                    os.environ["HTTPS_PROXY"] = proxy_url
                else:
                    os.environ.pop("HTTP_PROXY", None)
                    os.environ.pop("HTTPS_PROXY", None)
                    
                chatbot = MetroChatbot(api_key=api_key)
                answer = chatbot.generate_insights(st.session_state.lp_res, st.session_state.ga_res, user_q)
                st.write(answer)