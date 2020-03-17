"""
Medical Billing Analysis Page
Comprehensive billing analytics, revenue cycle management, and financial insights
"""
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path
import sys
from datetime import datetime, timedelta

sys.path.append(str(Path(__file__).parent.parent / 'src'))
from utils.helpers import format_currency, format_percentage

st.set_page_config(page_title="Medical Billing", page_icon="💰", layout="wide")

st.title("💰 Medical Billing & Revenue Cycle Analysis")
st.markdown("Comprehensive billing analytics, claims management, and financial insights")

# Check if data is loaded
if not st.session_state.get('data_generated', False):
    st.warning("⚠ No data loaded. Please generate or load data from the home page.")
    if st.button("← Go to Home"):
        st.switch_page("app.py")
    st.stop()

# Get data
encounters_df = st.session_state.encounters_df.copy()
patients_df = st.session_state.patients_df.copy()

# Add billing-specific columns if not present
if 'claim_status' not in encounters_df.columns:
    np.random.seed(42)
    encounters_df['claim_status'] = np.random.choice(
        ['Paid', 'Pending', 'Denied', 'Appealed'], 
        size=len(encounters_df),
        p=[0.75, 0.15, 0.08, 0.02]
    )
    encounters_df['payment_received'] = encounters_df.apply(
        lambda x: x['total_cost'] * 0.95 if x['claim_status'] == 'Paid' else 0, axis=1
    )
    encounters_df['days_to_payment'] = np.random.randint(15, 90, size=len(encounters_df))
    encounters_df['payer_type'] = np.random.choice(
        ['Medicare', 'Medicaid', 'Private Insurance', 'Self-Pay'],
        size=len(encounters_df),
        p=[0.35, 0.25, 0.30, 0.10]
    )

# Tabs
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📊 Billing Overview", 
    "💳 Revenue Cycle", 
    "📋 Claims Management",
    "🏥 Payer Analysis",
    "📈 Financial Trends"
])

with tab1:
    st.markdown("### 💰 Billing Overview & Key Metrics")
    
    # Key Financial Metrics
    col1, col2, col3, col4, col5 = st.columns(5)
    
    total_charges = encounters_df['total_cost'].sum()
    total_payments = encounters_df['payment_received'].sum()
    collection_rate = (total_payments / total_charges * 100) if total_charges > 0 else 0
    avg_charge = encounters_df['total_cost'].mean()
    total_claims = len(encounters_df)
    
    with col1:
        st.metric("Total Charges", format_currency(total_charges))
    
    with col2:
        st.metric("Total Payments", format_currency(total_payments))
    
    with col3:
        st.metric("Collection Rate", f"{collection_rate:.1f}%")
    
    with col4:
        st.metric("Avg Charge", format_currency(avg_charge))
    
    with col5:
        st.metric("Total Claims", f"{total_claims:,}")
    
    st.markdown("---")
    
    # Billing by Status
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### 📊 Claims by Status")
        
        status_counts = encounters_df['claim_status'].value_counts()
        status_amounts = encounters_df.groupby('claim_status')['total_cost'].sum()
        
        fig = go.Figure(data=[
            go.Bar(name='Count', x=status_counts.index, y=status_counts.values, yaxis='y', offsetgroup=1),
            go.Bar(name='Amount', x=status_amounts.index, y=status_amounts.values, yaxis='y2', offsetgroup=2)
        ])
        
        fig.update_layout(
            yaxis=dict(title='Count'),
            yaxis2=dict(title='Amount ($)', overlaying='y', side='right'),
            barmode='group',
            height=350
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.markdown("#### 💳 Revenue by Payer Type")
        
        payer_revenue = encounters_df.groupby('payer_type')['payment_received'].sum().sort_values(ascending=False)
        
        fig = px.pie(
            values=payer_revenue.values,
            names=payer_revenue.index,
            hole=0.4,
            color_discrete_sequence=px.colors.qualitative.Set3
        )
        fig.update_traces(textposition='inside', textinfo='percent+label')
        fig.update_layout(height=350)
        st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    
    # Detailed Billing Table
    st.markdown("#### 📋 Detailed Billing Records")
    
    # Filters
    col1, col2, col3 = st.columns(3)
    
    with col1:
        status_filter = st.multiselect(
            "Filter by Status",
            options=encounters_df['claim_status'].unique(),
            default=encounters_df['claim_status'].unique()
        )
    
    with col2:
        payer_filter = st.multiselect(
            "Filter by Payer",
            options=encounters_df['payer_type'].unique(),
            default=encounters_df['payer_type'].unique()
        )
    
    with col3:
        min_amount = st.number_input("Min Amount", value=0, step=100)
    
    # Apply filters
    filtered_df = encounters_df[
        (encounters_df['claim_status'].isin(status_filter)) &
        (encounters_df['payer_type'].isin(payer_filter)) &
        (encounters_df['total_cost'] >= min_amount)
    ]
    
    # Display table
    display_cols = ['encounter_id', 'patient_id', 'encounter_class', 'total_cost', 
                   'payment_received', 'claim_status', 'payer_type', 'days_to_payment']
    
    st.dataframe(
        filtered_df[display_cols].head(100).style.format({
            'total_cost': lambda x: format_currency(x),
            'payment_received': lambda x: format_currency(x)
        }),
        use_container_width=True,
        hide_index=True
    )
    
    st.caption(f"Showing {len(filtered_df):,} of {len(encounters_df):,} claims")

with tab2:
    st.markdown("### 💳 Revenue Cycle Management")
    
    # Revenue Cycle Metrics
    col1, col2, col3, col4 = st.columns(4)
    
    avg_days_to_payment = encounters_df[encounters_df['claim_status'] == 'Paid']['days_to_payment'].mean()
    denial_rate = (len(encounters_df[encounters_df['claim_status'] == 'Denied']) / len(encounters_df) * 100)
    pending_amount = encounters_df[encounters_df['claim_status'] == 'Pending']['total_cost'].sum()
    denied_amount = encounters_df[encounters_df['claim_status'] == 'Denied']['total_cost'].sum()
    
    with col1:
        st.metric("Avg Days to Payment", f"{avg_days_to_payment:.0f} days")
    
    with col2:
        st.metric("Denial Rate", f"{denial_rate:.1f}%", 
                 delta="Good" if denial_rate < 10 else "High")
    
    with col3:
        st.metric("Pending Claims", format_currency(pending_amount))
    
    with col4:
        st.metric("Denied Claims", format_currency(denied_amount))
    
    st.markdown("---")
    
    # Days to Payment Distribution
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### ⏱️ Days to Payment Distribution")
        
        paid_claims = encounters_df[encounters_df['claim_status'] == 'Paid']
        
        fig = px.histogram(
            paid_claims,
            x='days_to_payment',
            nbins=30,
            color_discrete_sequence=['#1f77b4']
        )
        fig.update_layout(
            xaxis_title='Days to Payment',
            yaxis_title='Count',
            height=350
        )
        st.plotly_chart(fig, use_container_width=True)
        
        # Statistics
        col_a, col_b, col_c = st.columns(3)
        col_a.metric("Min", f"{paid_claims['days_to_payment'].min():.0f} days")
        col_b.metric("Median", f"{paid_claims['days_to_payment'].median():.0f} days")
        col_c.metric("Max", f"{paid_claims['days_to_payment'].max():.0f} days")
    
    with col2:
        st.markdown("#### 📊 Payment Status Funnel")
        
        status_order = ['Paid', 'Pending', 'Appealed', 'Denied']
        status_data = encounters_df['claim_status'].value_counts()
        
        fig = go.Figure(go.Funnel(
            y=status_order,
            x=[status_data.get(s, 0) for s in status_order],
            textinfo="value+percent initial"
        ))
        fig.update_layout(height=350)
        st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    
    # Aging Analysis
    st.markdown("#### 📅 Accounts Receivable Aging")
    
    # Create aging buckets
    pending_claims = encounters_df[encounters_df['claim_status'].isin(['Pending', 'Appealed'])]
    
    def get_aging_bucket(days):
        if days <= 30:
            return '0-30 days'
        elif days <= 60:
            return '31-60 days'
        elif days <= 90:
            return '61-90 days'
        else:
            return '90+ days'
    
    pending_claims['aging_bucket'] = pending_claims['days_to_payment'].apply(get_aging_bucket)
    
    aging_summary = pending_claims.groupby('aging_bucket').agg({
        'encounter_id': 'count',
        'total_cost': 'sum'
    }).reset_index()
    aging_summary.columns = ['Aging Bucket', 'Count', 'Amount']
    
    # Order buckets
    bucket_order = ['0-30 days', '31-60 days', '61-90 days', '90+ days']
    aging_summary['Aging Bucket'] = pd.Categorical(aging_summary['Aging Bucket'], categories=bucket_order, ordered=True)
    aging_summary = aging_summary.sort_values('Aging Bucket')
    
    # Only plot if we have data
    if len(aging_summary) > 0:
        col1, col2 = st.columns([2, 1])
        
        with col1:
            fig = px.bar(
                aging_summary,
                x='Aging Bucket',
                y='Amount',
                color='Aging Bucket',
                text='Amount',
                color_discrete_sequence=px.colors.sequential.Reds
            )
            fig.update_traces(texttemplate='%{text:$,.0f}', textposition='outside')
            fig.update_layout(height=350, showlegend=False)
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.dataframe(
                aging_summary.style.format({
                    'Amount': lambda x: format_currency(x)
                }),
                use_container_width=True,
                hide_index=True
            )
    else:
        st.info("No pending claims to show aging analysis")

with tab3:
    st.markdown("### 📋 Claims Management & Denial Analysis")
    
    # Denial Analysis
    denied_claims = encounters_df[encounters_df['claim_status'] == 'Denied']
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Total Denials", f"{len(denied_claims):,}")
    
    with col2:
        st.metric("Denied Amount", format_currency(denied_claims['total_cost'].sum()))
    
    with col3:
        denial_rate = len(denied_claims) / len(encounters_df) * 100
        st.metric("Denial Rate", f"{denial_rate:.2f}%")
    
    st.markdown("---")
    
    # Denials by Encounter Type
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### 🏥 Denials by Encounter Type")
        
        denials_by_type = denied_claims.groupby('encounter_class').agg({
            'encounter_id': 'count',
            'total_cost': 'sum'
        }).reset_index()
        denials_by_type.columns = ['Encounter Type', 'Count', 'Amount']
        
        fig = px.bar(
            denials_by_type,
            x='Encounter Type',
            y='Count',
            color='Amount',
            text='Count',
            color_continuous_scale='Reds'
        )
        fig.update_traces(textposition='outside')
        fig.update_layout(height=350)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.markdown("#### 💳 Denials by Payer")
        
        denials_by_payer = denied_claims.groupby('payer_type').agg({
            'encounter_id': 'count',
            'total_cost': 'sum'
        }).reset_index()
        denials_by_payer.columns = ['Payer', 'Count', 'Amount']
        
        fig = px.pie(
            denials_by_payer,
            values='Count',
            names='Payer',
            hole=0.4
        )
        fig.update_traces(textposition='inside', textinfo='percent+label')
        fig.update_layout(height=350)
        st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    
    # Claims Performance
    st.markdown("#### 📊 Claims Performance Metrics")
    
    performance_data = []
    for payer in encounters_df['payer_type'].unique():
        payer_claims = encounters_df[encounters_df['payer_type'] == payer]
        
        performance_data.append({
            'Payer': payer,
            'Total Claims': len(payer_claims),
            'Paid': len(payer_claims[payer_claims['claim_status'] == 'Paid']),
            'Denied': len(payer_claims[payer_claims['claim_status'] == 'Denied']),
            'Pending': len(payer_claims[payer_claims['claim_status'] == 'Pending']),
            'Denial Rate': len(payer_claims[payer_claims['claim_status'] == 'Denied']) / len(payer_claims) * 100,
            'Avg Days to Payment': payer_claims[payer_claims['claim_status'] == 'Paid']['days_to_payment'].mean()
        })
    
    performance_df = pd.DataFrame(performance_data)
    
    st.dataframe(
        performance_df.style.format({
            'Denial Rate': '{:.2f}%',
            'Avg Days to Payment': '{:.0f} days'
        }).background_gradient(subset=['Denial Rate'], cmap='RdYlGn_r'),
        use_container_width=True,
        hide_index=True
    )

with tab4:
    st.markdown("### 🏥 Payer Analysis & Mix")
    
    # Payer Mix
    col1, col2, col3 = st.columns(3)
    
    payer_counts = encounters_df['payer_type'].value_counts()
    payer_revenue = encounters_df.groupby('payer_type')['payment_received'].sum()
    
    with col1:
        st.metric("Total Payers", len(payer_counts))
    
    with col2:
        top_payer = payer_revenue.idxmax()
        st.metric("Top Payer", top_payer)
    
    with col3:
        top_payer_pct = payer_revenue.max() / payer_revenue.sum() * 100
        st.metric("Top Payer %", f"{top_payer_pct:.1f}%")
    
    st.markdown("---")
    
    # Payer Comparison
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### 📊 Payer Mix by Volume")
        
        fig = px.bar(
            x=payer_counts.index,
            y=payer_counts.values,
            color=payer_counts.values,
            color_continuous_scale='Blues',
            text=payer_counts.values
        )
        fig.update_traces(textposition='outside')
        fig.update_layout(
            xaxis_title='Payer Type',
            yaxis_title='Number of Claims',
            height=350,
            showlegend=False
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.markdown("#### 💰 Payer Mix by Revenue")
        
        fig = px.bar(
            x=payer_revenue.index,
            y=payer_revenue.values,
            color=payer_revenue.values,
            color_continuous_scale='Greens',
            text=payer_revenue.values
        )
        fig.update_traces(texttemplate='$%{text:,.0f}', textposition='outside')
        fig.update_layout(
            xaxis_title='Payer Type',
            yaxis_title='Revenue ($)',
            height=350,
            showlegend=False
        )
        st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    
    # Payer Performance Details
    st.markdown("#### 📋 Payer Performance Details")
    
    payer_details = []
    for payer in encounters_df['payer_type'].unique():
        payer_data = encounters_df[encounters_df['payer_type'] == payer]
        
        payer_details.append({
            'Payer': payer,
            'Claims': len(payer_data),
            'Total Charges': payer_data['total_cost'].sum(),
            'Total Payments': payer_data['payment_received'].sum(),
            'Collection Rate': (payer_data['payment_received'].sum() / payer_data['total_cost'].sum() * 100),
            'Avg Charge': payer_data['total_cost'].mean(),
            'Avg Payment': payer_data['payment_received'].mean(),
            'Denial Rate': (len(payer_data[payer_data['claim_status'] == 'Denied']) / len(payer_data) * 100)
        })
    
    payer_details_df = pd.DataFrame(payer_details)
    
    st.dataframe(
        payer_details_df.style.format({
            'Total Charges': lambda x: format_currency(x),
            'Total Payments': lambda x: format_currency(x),
            'Collection Rate': '{:.1f}%',
            'Avg Charge': lambda x: format_currency(x),
            'Avg Payment': lambda x: format_currency(x),
            'Denial Rate': '{:.1f}%'
        }).background_gradient(subset=['Collection Rate'], cmap='RdYlGn'),
        use_container_width=True,
        hide_index=True
    )

with tab5:
    st.markdown("### 📈 Financial Trends & Forecasting")
    
    # Add date column if not present
    if 'start_date' in encounters_df.columns:
        encounters_df['billing_month'] = pd.to_datetime(encounters_df['start_date']).dt.to_period('M')
        
        # Monthly Revenue Trend
        st.markdown("#### 💰 Monthly Revenue Trend")
        
        monthly_revenue = encounters_df.groupby('billing_month').agg({
            'total_cost': 'sum',
            'payment_received': 'sum',
            'encounter_id': 'count'
        }).reset_index()
        
        monthly_revenue['billing_month'] = monthly_revenue['billing_month'].astype(str)
        
        fig = go.Figure()
        
        fig.add_trace(go.Scatter(
            x=monthly_revenue['billing_month'],
            y=monthly_revenue['total_cost'],
            name='Charges',
            mode='lines+markers',
            line=dict(color='#1f77b4', width=2)
        ))
        
        fig.add_trace(go.Scatter(
            x=monthly_revenue['billing_month'],
            y=monthly_revenue['payment_received'],
            name='Payments',
            mode='lines+markers',
            line=dict(color='#2ca02c', width=2)
        ))
        
        fig.update_layout(
            xaxis_title='Month',
            yaxis_title='Amount ($)',
            height=400,
            hovermode='x unified'
        )
        st.plotly_chart(fig, use_container_width=True)
        
        st.markdown("---")
        
        # Monthly Metrics
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("#### 📊 Monthly Claims Volume")
            
            fig = px.bar(
                monthly_revenue,
                x='billing_month',
                y='encounter_id',
                color='encounter_id',
                color_continuous_scale='Blues'
            )
            fig.update_layout(
                xaxis_title='Month',
                yaxis_title='Number of Claims',
                height=350,
                showlegend=False
            )
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.markdown("#### 💳 Monthly Collection Rate")
            
            monthly_revenue['collection_rate'] = (monthly_revenue['payment_received'] / monthly_revenue['total_cost'] * 100)
            
            fig = px.line(
                monthly_revenue,
                x='billing_month',
                y='collection_rate',
                markers=True
            )
            fig.update_layout(
                xaxis_title='Month',
                yaxis_title='Collection Rate (%)',
                height=350
            )
            fig.add_hline(y=monthly_revenue['collection_rate'].mean(), 
                         line_dash="dash", line_color="red",
                         annotation_text="Average")
            st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Date information not available for trend analysis")

# Export functionality
st.markdown("---")
st.markdown("### 📥 Export Billing Data")

col1, col2, col3 = st.columns(3)

with col1:
    if st.button("📊 Export All Claims", use_container_width=True):
        csv = encounters_df.to_csv(index=False)
        st.download_button(
            label="Download CSV",
            data=csv,
            file_name=f"billing_claims_{datetime.now().strftime('%Y%m%d')}.csv",
            mime="text/csv"
        )

with col2:
    if st.button("❌ Export Denials", use_container_width=True):
        denials_csv = denied_claims.to_csv(index=False)
        st.download_button(
            label="Download CSV",
            data=denials_csv,
            file_name=f"denied_claims_{datetime.now().strftime('%Y%m%d')}.csv",
            mime="text/csv"
        )

with col3:
    if st.button("⏳ Export Pending", use_container_width=True):
        pending_csv = encounters_df[encounters_df['claim_status'] == 'Pending'].to_csv(index=False)
        st.download_button(
            label="Download CSV",
            data=pending_csv,
            file_name=f"pending_claims_{datetime.now().strftime('%Y%m%d')}.csv",
            mime="text/csv"
        )

# Footer
st.markdown("---")
st.caption("💡 Tip: Monitor denial rates and days to payment to optimize revenue cycle")
