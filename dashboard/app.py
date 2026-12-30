from pathlib import Path
import pandas as pd, plotly.express as px, streamlit as st

DATA = Path(__file__).resolve().parent.parent / 'data'
SAGE, CORAL, PLUM, AMBER = '#6B8F71', '#E85D75', '#713F5C', '#E9A23B'
COLORS = {'No': SAGE, 'Yes': CORAL}
st.set_page_config(page_title='Churn Insights', page_icon='📊', layout='wide')
st.markdown('''<style>
.stApp{background:#FFF8F0}
section[data-testid="stSidebar"]{background:linear-gradient(180deg,#713F5C,#4A2C40)}
section[data-testid="stSidebar"] *{color:#FFF7ED!important}
[data-testid="stAppViewContainer"]{background:#FFF8F0}
.hero{background:linear-gradient(110deg,#713F5C,#E85D75,#E9A23B);color:#fff;padding:22px 28px;border-radius:16px;margin-bottom:16px;box-shadow:0 8px 22px rgba(113,63,92,.14)}
.hero h1{color:#fff;margin:0;padding:0;font-size:2rem}.hero p{color:#fff;margin:6px 0 0;opacity:1}
.card{background:#FFFDFC;color:#713F5C;border-radius:14px;padding:16px 18px;border-top:5px solid;box-shadow:0 5px 16px rgba(113,63,92,.10);margin-bottom:14px}
.card small{color:#7A6571}.card b{display:block;font-size:1.8rem}
div[data-testid="stPlotlyChart"], div[data-testid="stDataFrame"]{background:#FFFDFC;border:1px solid #F1DCC9;border-radius:14px;padding:8px;box-shadow:0 5px 16px rgba(113,63,92,.08)}
h1,h2,h3,h4,p,small,label{color:#713F5C}
</style>''', unsafe_allow_html=True)

@st.cache_data
def load():
    return pd.read_csv(DATA / 'telco_churn_clean.csv'), pd.read_csv(DATA / 'at_risk_customers.csv')

df, risk = load()

with st.sidebar:
    st.title('📊 Churn Insights')
    page = st.radio('Menu', ['🏠 Overview', '🔍 Churn drivers', '🎯 At-risk customers', '💡 Recommendations'])
    st.divider()
    st.subheader('Filters')
    for col, label in [('Contract', 'Contract'), ('InternetService', 'Internet service'), ('PaymentMethod', 'Payment method')]:
        picked = st.multiselect(label, sorted(df[col].unique()), placeholder='All')
        if picked:
            df = df[df[col].isin(picked)]
    lo, hi = st.slider('Tenure (months)', 0, 72, (0, 72))
    df = df[df.tenure.between(lo, hi)]

st.markdown('<div class="hero"><h1>Customer Churn Dashboard</h1><p>Who is leaving, what goes with it, and whom to contact first</p></div>', unsafe_allow_html=True)
if df.empty:
    st.warning('No customers match these filters.')
    st.stop()

lost = df.loc[df.ChurnFlag == 1, 'MonthlyCharges'].sum()
cards = [('👥 Customers', f'{len(df):,}', PLUM), ('📉 Churn rate', f'{df.ChurnFlag.mean():.1%}', CORAL),
         ('💳 Avg monthly charge', f'{df.MonthlyCharges.mean():.2f}', SAGE), ('⚠️ Monthly charges lost', f'{lost:,.0f}', AMBER)]
for box, (label, value, color) in zip(st.columns(4), cards):
    box.markdown(f'<div class="card" style="border-color:{color}"><small>{label}</small><b>{value}</b></div>', unsafe_allow_html=True)

def show(fig, box=st):
    fig.update_layout(
        paper_bgcolor='#FFFDFC',
        plot_bgcolor='#FFFDFC',
        font_color=PLUM,
        height=460,
        margin=dict(l=55, r=20, t=60, b=50),
        dragmode=False
    )
    box.plotly_chart(
        fig,
        theme=None,
        use_container_width=True,
        config={
            'staticPlot': True,
            'displayModeBar': False,
            'responsive': False
        }
    )

def rate(col, title, box):
    g = df.groupby(col, as_index=False).ChurnFlag.mean()
    fig = px.bar(g, x=col, y='ChurnFlag', title=title, text_auto='.1%', color='ChurnFlag',
                 color_continuous_scale=[SAGE, AMBER, CORAL], range_color=[0, .5])
    fig.update_layout(coloraxis_showscale=False)
    fig.update_yaxes(tickformat='.0%', title='Churn rate', gridcolor='#E6EBF2')
    fig.update_xaxes(title='')
    show(fig, box)

if page.endswith('Overview'):
    a, b = st.columns(2)
    show(px.pie(df, names='Churn', hole=.6, color='Churn', color_discrete_map=COLORS, title='Stayed (No) vs left (Yes)'), a)
    rate('Contract', 'Churn rate by contract', b)
    tenure = px.histogram(
        df,
        x='tenure',
        color='Churn',
        nbins=24,
        barmode='stack',
        opacity=.95,
        color_discrete_map=COLORS,
        title='Tenure in months'
    )
    tenure.update_xaxes(range=[0, 72], title='Tenure (months)', gridcolor='#EDF0F3')
    tenure.update_yaxes(title='Customers', rangemode='tozero', gridcolor='#EDF0F3')
    show(tenure)
elif page.endswith('drivers'):
    a, b = st.columns(2)
    rate('TenureGroup', 'By tenure (months)', a)
    rate('InternetService', 'By internet service', b)
    rate('PaymentMethod', 'By payment method', a)
    rate('TechSupport', 'By tech support', b)
    show(px.box(df, x='Churn', y='MonthlyCharges', color='Churn', color_discrete_map=COLORS, title='Monthly charges'))
elif page.endswith('customers'):
    st.subheader('Active customers to contact first')
    st.caption('The risk score ranks customers. It is not an exact probability.')
    n = st.slider('How many to show', 10, 200, 50, step=10)
    top = risk[risk.customerID.isin(df.customerID)].head(n)
    st.dataframe(top, hide_index=True, column_config={'RiskScore': st.column_config.ProgressColumn('Risk score', min_value=0, max_value=1, format='%.2f')})
    st.download_button('⬇️ Download list', top.to_csv(index=False), 'at_risk.csv', type='primary')
else:
    st.subheader('Actions based on all customers')
    items = [('📅 Annual plans', 'Month-to-month churn is 42.7% against 2.8% on two-year. Offer a benefit for switching.', CORAL),
             ('🤝 First-year care', 'Churn is 47.4% in months 0-12. Add onboarding calls and check-ins.', AMBER),
             ('🔁 Auto-pay', 'Electronic check users churn at 45.3%. Reward automatic payment.', SAGE),
             ('🛠️ Tech support trial', 'Churn is 41.6% without it against 15.2% with it. Trial it for new users.', PLUM)]
    cols = st.columns(2)
    for i, (title, text, color) in enumerate(items):
        cols[i % 2].markdown(f'<div class="card" style="border-color:{color}"><h4>{title}</h4>{text}</div>', unsafe_allow_html=True)
    st.info('These are associations in sample data. Test each action on a control group before rollout.')
