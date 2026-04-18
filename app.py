import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
import streamlit as st 
# 1. Page Configuration
st.set_page_config(page_title="Brain Bytes Dashboard", layout="wide")

# Sidebar Branding
st.sidebar.title("🧠 Brain Bytes")
st.sidebar.markdown("### *Your Gateway to Creative Productivity*")
st.sidebar.write("---")
st.sidebar.info("personal assistant for productivity ")

# 2. Data Loading
@st.cache_data
def load_data():
    # Ensure the filename matches your actual dataset perfectly
    return pd.read_csv('productivity_tracker_dataset.csv')

df = load_data()
st.title("🚀 Human Performance Optimization Dashboard")
st.write("Visualizing productivity insights over a 12-week period.")
st.write("---")
    
if st.checkbox("Show Raw Data"):
    st.subheader("Raw Data")
    st.dataframe(df.head())  # Show first 5 rows

# Divide the page into 3 Tabsfor organization
tab1, tab2, tab3 = st.tabs(["📅 Weekly Trends", "🎯 Productivity Drivers", "🔄 The Mix & Correlations"])

# ==========================================
# TAB 1: Weekly Trends
# ==========================================
with tab1:
    st.header("Weekly Activity Tracking")
    
    # 1. Grouped Bar Chart (Weekly hours comparison)
    weekly_data = df.groupby('Week').agg({
        'StudyHours': 'mean', 
        'WorkHours': 'mean',
        'ScreenTimeHours': 'mean', # Change to 'ScreenTimeHours' if that is your column name
        'ExerciseHours': 'mean'    # Change to 'ExerciseHours' if that is your column name
    }).reset_index()

    fig1, ax1 = plt.subplots(figsize=(14, 6))
    width = 0.2
    x = weekly_data['Week']
    
    ax1.bar(x - 1.5*width, weekly_data['StudyHours'], width, label='Study Hours', color='#9b59b6')
    ax1.bar(x - 0.5*width, weekly_data['WorkHours'], width, label='Work Hours', color='#3498db')
    ax1.bar(x + 0.5*width, weekly_data['ScreenTimeHours'], width, label='Screen Time', color='#e74c3c')
    ax1.bar(x + 1.5*width, weekly_data['ExerciseHours'], width, label='Exercise', color='#f1c40f')
    
    ax1.set_title("Weekly Comparison of Activity Hours", fontsize=14, fontweight='bold')
    ax1.set_xticks(range(1, 13))
    ax1.legend()
    ax1.grid(axis='y', linestyle='--', alpha=0.3)
    st.pyplot(fig1)

    # 2. Metric Cards for highest and lowest weeks
    st.subheader("📊 Weekly Extremes (Highs & Lows)")
    cols = st.columns(4)
    activities = {'Study': 'StudyHours', 'Work': 'WorkHours', 'Screen Time': 'ScreenTime', 'Exercise': 'Exercise'}
    
    for i, (label, col_name) in enumerate(activities.items()):
        if col_name in weekly_data.columns:
            max_w = weekly_data[col_name].idxmax() + 1 # +1 because weeks are 1-indexed
            max_val = weekly_data[col_name].max()
            with cols[i]:
                st.metric(f"Peak {label}", f"Week {max_w}", f"{max_val:.1f} hrs")

# ==========================================
# TAB 2: Productivity Drivers
# ==========================================
with tab2:
    st.header("What Affects Productivity?")
    # Split the tab into two columns to display graphs side-by-side
    col1, col2 = st.columns(2) 

    with col1:
        # 1. Impact of Occupations
        st.subheader("Average Productivity per Occupation")
        if 'Occupation' in df.columns:
            occ_rank = df.groupby('Occupation')['ProductivityScore'].mean().sort_values(ascending=False).reset_index()
            fig2, ax2 = plt.subplots(figsize=(8, 5))
            sns.barplot(x='Occupation', y='ProductivityScore', data=occ_rank, palette='coolwarm', ax=ax2)
            st.pyplot(fig2)

        # 2. Impact of Exercise (Regplot)
        st.subheader("Exercise Impact on Productivity")
        fig3, ax3 = plt.subplots(figsize=(8, 5))
        sns.regplot(x='ExerciseHours', y='ProductivityScore', data=df, scatter_kws={'alpha':0.4, 'color':'teal'}, line_kws={'color':'red'}, ax=ax3)
        st.pyplot(fig3)

    with col2:
        # 3. Impact of Screen Time
        st.subheader("Impact of Screen Time")
        fig4, ax4 = plt.subplots(figsize=(8, 5))
        sns.scatterplot(x='ScreenTimeHours', y='ProductivityScore', data=df, ax=ax4, color='#8e44ad', alpha=0.6)
        st.pyplot(fig4)

        # 4. Ideal Performance Zone (Hexbin)
        st.subheader("The Ideal Performance Zone")
        fig5, ax5 = plt.subplots(figsize=(8, 5))
        hb = ax5.hexbin(df['WorkHours'], df['ProductivityScore'], gridsize=15, cmap='Blues')
        plt.colorbar(hb, label='Density (Number of Days)')
        ax5.set_xlabel('Work Hours')
        ax5.set_ylabel('Productivity Score')
        st.pyplot(fig5)

# ==========================================
# TAB 3: The Mix & Correlations
# ==========================================
with tab3:
    st.header("The Mix: Weekly Progress & Statistical Correlations")
    col3, col4 = st.columns(2)

    with col3:
        # 1. Weekly Productivity Evolution
        st.subheader("12-Week Productivity Evolution")
        weekly_prod = df.groupby('Week')['ProductivityScore'].mean().reset_index()
        fig6, ax6 = plt.subplots(figsize=(8, 5))
        sns.lineplot(x='Week', y='ProductivityScore', data=weekly_prod, color='darkorange', marker='D', linestyle='--', ax=ax6)
        ax6.set_xticks(range(1, 13))
        ax6.grid(axis='y', linestyle='--', alpha=0.3)
        st.pyplot(fig6)

        # Growth Calculation
        start_val = weekly_prod['ProductivityScore'].iloc[0]
        end_val = weekly_prod['ProductivityScore'].iloc[-1]
        if end_val > start_val:
            st.success(f"📈 Positive Growth Detected: Your score improved from {start_val:.2f} to {end_val:.2f}")

    with col4:
        # 2. Correlation Matrix (Heatmap)
        st.subheader("Correlation Matrix (How things interlock)")
        fig7, ax7 = plt.subplots(figsize=(8, 5.5))
        # Select only numerical columns to avoid Heatmap errors
        corr = df.select_dtypes(include=['float64', 'int64']).corr()
        sns.heatmap(corr, annot=True, cmap='coolwarm', fmt=".2f", ax=ax7)
        st.pyplot(fig7)

st.write("---")

# Celebration Button
if st.button('Celebrate Success! 🎊'):
    st.balloons()