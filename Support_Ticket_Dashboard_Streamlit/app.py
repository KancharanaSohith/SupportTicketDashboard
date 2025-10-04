import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import numpy as np
from data_processor import DataProcessor
from analytics import AnalyticsEngine

# Page configuration
st.set_page_config(
    page_title="Support Ticket Analytics Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for Power BI-like styling
st.markdown("""
<style>
    .main > div {
        padding-top: 2rem;
    }
    .stMetric {
        background-color: white;
        border: 1px solid #e1dfdd;
        padding: 1rem;
        border-radius: 8px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    .stSelectbox > div > div {
        background-color: white;
    }
    .metric-container {
        background-color: #f8f9fa;
        padding: 1rem;
        border-radius: 8px;
        margin: 0.5rem 0;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 2px;
    }
    .stTabs [data-baseweb="tab"] {
        background-color: #f1f3f4;
        border-radius: 8px 8px 0 0;
        padding: 0.5rem 1rem;
    }
    .stTabs [aria-selected="true"] {
        background-color: #0078d4;
        color: white;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
def initialize_session_state():
    """Initialize all session state variables"""
    if 'data_processor' not in st.session_state:
        st.session_state.data_processor = DataProcessor()
    if 'analytics_engine' not in st.session_state:
        st.session_state.analytics_engine = AnalyticsEngine()
    if 'current_data' not in st.session_state:
        # Generate default demo data on first load
        try:
            # Start with smaller dataset to avoid recursion
            default_data = st.session_state.data_processor.generate_demo_data(count=100, months=3, automation_rate=0.25)
            st.session_state.current_data = default_data
            st.session_state.filtered_data = default_data
        except Exception as e:
            # Fallback: create minimal demo data
            st.session_state.current_data = create_minimal_demo_data()
            st.session_state.filtered_data = st.session_state.current_data
    if 'filtered_data' not in st.session_state:
        st.session_state.filtered_data = st.session_state.current_data

def create_minimal_demo_data():
    """Create minimal demo data as fallback"""
    import pandas as pd
    from datetime import datetime, timedelta
    
    tickets = []
    for i in range(20):  # Just 20 tickets for safety
        ticket_date = datetime.now() - timedelta(days=i*3)
        uses_automation = i % 4 == 0  # 25% automation
        
        tickets.append({
            "id": f"TKT-{1000 + i}",
            "title": ["Login Issues", "Performance Issues", "Bug Report"][i % 3],
            "description": ["Authentication Problems", "System Performance", "Software Bugs"][i % 3],
            "resolution_category": ["Password Reset", "Performance Fix", "Bug Fix"][i % 3],
            "resolution_description": f"Resolved issue {i+1}",
            "priority": ["P1", "P2", "P3"][i % 3],
            "created_date": ticket_date.strftime("%Y-%m-%d"),
            "resolved_date": (ticket_date + timedelta(hours=2)).strftime("%Y-%m-%d"),
            "uses_automation": uses_automation,
            "automation_type": "Type1 Automation" if uses_automation else "",
            "resolution_time_hours": 2.0,
            "effort_saved_hours": 1.0 if uses_automation else 0.0,
            "cost_saved_usd": 100.0 if uses_automation else 0.0
        })
    
    return pd.DataFrame(tickets)

# Initialize session state at the start
initialize_session_state()

def main():
    # Ensure session state is initialized
    initialize_session_state()
    
    # Header
    st.title("📊 Support Ticket Analytics Dashboard")
    st.markdown("**Advanced analytics with AI-powered insights using spaCy**")
    
    # Sidebar for data management
    with st.sidebar:
        st.header("🔧 Data Management")
        
        # Data source selection
        data_source = st.selectbox(
            "Choose Data Source",
            ["📁 Upload File", "🎲 Generate Demo Data", "🔗 ServiceNow API (Future)"],
            key="data_source"
        )
        
        if data_source == "📁 Upload File":
            handle_file_upload()
        elif data_source == "🎲 Generate Demo Data":
            handle_demo_data()
        
        # Show current data info
        if st.session_state.current_data is not None:
            st.info(f"📊 Current data: {len(st.session_state.current_data)} tickets loaded")
        
        # Data status
        if st.session_state.current_data is not None:
            st.success(f"✅ Data loaded: {len(st.session_state.current_data)} tickets")
            
            # Date range filter
            st.subheader("📅 Date Filter")
            df = st.session_state.current_data
            min_date = pd.to_datetime(df['created_date']).min().date()
            max_date = pd.to_datetime(df['created_date']).max().date()
            
            date_range = st.date_input(
                "Select Date Range",
                value=[min_date, max_date],
                min_value=min_date,
                max_value=max_date
            )
            
            if len(date_range) == 2:
                # Filter data based on date range
                filtered_data = filter_data_by_date(df, date_range[0], date_range[1])
                st.session_state.filtered_data = filtered_data
            else:
                st.session_state.filtered_data = df
    
    # Main dashboard
    if st.session_state.current_data is not None:
        display_dashboard()
    else:
        display_welcome_screen()

def handle_file_upload():
    """Handle file upload and processing"""
    uploaded_file = st.file_uploader(
        "Upload CSV or Excel file",
        type=['csv', 'xlsx', 'xls'],
        help="Upload your support ticket data"
    )
    
    if uploaded_file is not None:
        try:
            with st.spinner("Processing file..."):
                # Load file
                if uploaded_file.name.endswith('.csv'):
                    df = pd.read_csv(uploaded_file)
                else:
                    df = pd.read_excel(uploaded_file)
                
                st.success(f"File loaded: {len(df)} rows, {len(df.columns)} columns")
                
                # Column mapping
                st.subheader("🔗 Column Mapping")
                col_mapping = {}
                
                required_columns = {
                    'title': 'Title',
                    'description': 'Description',
                    'resolution_category': 'Resolution Category',
                    'resolution_description': 'Resolution Description',
                    'priority': 'Priority',
                    'created_date': 'Created Date'
                }
                
                for key, label in required_columns.items():
                    col_mapping[key] = st.selectbox(
                        f"Select column for {label}",
                        [''] + list(df.columns),
                        key=f"mapping_{key}"
                    )
                
                if st.button("🚀 Process Data", type="primary"):
                    processed_data = st.session_state.data_processor.process_uploaded_data(df, col_mapping)
                    if processed_data is not None:
                        st.session_state.current_data = processed_data
                        st.session_state.filtered_data = processed_data
                        st.rerun()
                        
        except Exception as e:
            st.error(f"Error processing file: {str(e)}")

def handle_demo_data():
    """Handle demo data generation"""
    st.subheader("🎲 Demo Data Configuration")
    
    col1, col2 = st.columns(2)
    with col1:
        ticket_count = st.number_input("Number of Tickets", 100, 2000, 500, step=50)
        months = st.number_input("Time Period (Months)", 1, 24, 6)
    
    with col2:
        automation_rate = st.slider("Automation Rate (%)", 0, 100, 25)
        priority_distribution = st.selectbox(
            "Priority Distribution",
            ["Realistic (10% P1, 30% P2, 60% P3)", "High Priority Heavy", "Balanced"]
        )
    
    if st.button("🎯 Generate Demo Data", type="primary"):
        with st.spinner("Generating demo data..."):
            demo_data = st.session_state.data_processor.generate_demo_data(
                count=ticket_count,
                months=months,
                automation_rate=automation_rate/100
            )
            st.session_state.current_data = demo_data
            st.session_state.filtered_data = demo_data
            st.success(f"Generated {len(demo_data)} demo tickets!")
            st.rerun()

def filter_data_by_date(df, start_date, end_date):
    """Filter dataframe by date range"""
    df_copy = df.copy()
    df_copy['created_date'] = pd.to_datetime(df_copy['created_date'])
    return df_copy[
        (df_copy['created_date'].dt.date >= start_date) & 
        (df_copy['created_date'].dt.date <= end_date)
    ]

def display_welcome_screen():
    """Display welcome screen when no data is loaded"""
    st.markdown("""
    ## 🚀 Welcome to Support Ticket Analytics Dashboard
    
    ### Features:
    - **📊 Interactive Analytics**: Real-time charts and metrics
    - **🧠 AI-Powered Insights**: spaCy-based text analysis and categorization
    - **📈 Predictive Analytics**: Automation opportunity detection
    - **🔄 Multiple Data Sources**: File upload, demo data, and API integration
    - **📱 Responsive Design**: Works on desktop, tablet, and mobile
    
    ### Getting Started:
    1. **Upload your data** using the sidebar file uploader
    2. **Map your columns** to the required fields
    3. **Explore insights** across different dashboard tabs
    
    ### Or try the demo:
    - Select "Generate Demo Data" from the sidebar
    - Customize the parameters
    - Click "Generate Demo Data" to see the dashboard in action
    """)
    
    # Sample screenshots or demo content could go here
    col1, col2, col3 = st.columns(3)
    with col1:
        st.info("📁 **File Upload**\nSupports CSV and Excel files with intelligent column mapping")
    with col2:
        st.info("🤖 **AI Analytics**\nspaCy-powered text analysis for smart categorization")
    with col3:
        st.info("📊 **Interactive Charts**\nReal-time filtering and drill-down capabilities")

def display_dashboard():
    """Display the main dashboard with all analytics"""
    df = st.session_state.filtered_data
    
    # Overview metrics
    display_overview_metrics(df)
    
    # Dashboard tabs
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📊 Overview", 
        "🏷️ Categories", 
        "🤖 Automation", 
        "💰 ROI & Savings", 
        "📈 Trends & Predictions"
    ])
    
    with tab1:
        display_overview_tab(df)
    
    with tab2:
        display_categories_tab(df)
    
    with tab3:
        display_automation_tab(df)
    
    with tab4:
        display_roi_tab(df)
    
    with tab5:
        display_trends_tab(df)

def display_overview_metrics(df):
    """Display key metrics at the top"""
    col1, col2, col3, col4 = st.columns(4)
    
    total_tickets = len(df)
    automated_tickets = len(df[df['uses_automation'] == True])
    automation_rate = (automated_tickets / total_tickets * 100) if total_tickets > 0 else 0
    avg_resolution_time = df['resolution_time_hours'].mean()
    total_savings = df['cost_saved_usd'].sum()
    
    with col1:
        st.metric(
            "🎫 Total Tickets",
            f"{total_tickets:,}",
            delta=f"+{total_tickets - 450}" if total_tickets > 450 else None
        )
    
    with col2:
        st.metric(
            "🤖 Automation Rate",
            f"{automation_rate:.1f}%",
            delta=f"+{automation_rate - 25:.1f}%" if automation_rate > 25 else None
        )
    
    with col3:
        st.metric(
            "⏱️ Avg Resolution Time",
            f"{avg_resolution_time:.1f}h",
            delta=f"-{25 - avg_resolution_time:.1f}h" if avg_resolution_time < 25 else None,
            delta_color="inverse"
        )
    
    with col4:
        st.metric(
            "💰 Cost Savings",
            f"${total_savings:,.0f}",
            delta=f"+${total_savings - 15000:,.0f}" if total_savings > 15000 else None
        )

def display_overview_tab(df):
    """Display overview charts and analytics"""
    col1, col2 = st.columns(2)
    
    with col1:
        # Priority distribution
        st.subheader("Priority Distribution")
        priority_counts = df['priority'].value_counts()
        fig_priority = px.pie(
            values=priority_counts.values,
            names=priority_counts.index,
            color_discrete_map={'P1': '#d13438', 'P2': '#ff8c00', 'P3': '#107c10'}
        )
        fig_priority.update_layout(height=400)
        st.plotly_chart(fig_priority, use_container_width=True)
    
    with col2:
        # Automation vs Manual
        st.subheader("Automation vs Manual")
        automation_counts = df['uses_automation'].value_counts()
        automation_labels = ['Manual', 'Automated']
        fig_automation = px.pie(
            values=automation_counts.values,
            names=[automation_labels[i] for i in automation_counts.index],
            color_discrete_map={'Automated': '#0078d4', 'Manual': '#b3b0ad'}
        )
        fig_automation.update_layout(height=400)
        st.plotly_chart(fig_automation, use_container_width=True)

def display_categories_tab(df):
    """Display category analysis"""
    # Use spaCy analytics for intelligent categorization
    analytics = st.session_state.analytics_engine
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Title Categories")
        title_counts = df['title'].value_counts().head(10)
        fig_titles = px.bar(
            x=title_counts.values,
            y=title_counts.index,
            orientation='h',
            color=title_counts.values,
            color_continuous_scale='Blues'
        )
        fig_titles.update_layout(height=500, showlegend=False)
        st.plotly_chart(fig_titles, use_container_width=True)
    
    with col2:
        st.subheader("Resolution Categories")
        resolution_counts = df['resolution_category'].value_counts().head(10)
        fig_resolution = px.bar(
            x=resolution_counts.values,
            y=resolution_counts.index,
            orientation='h',
            color=resolution_counts.values,
            color_continuous_scale='Greens'
        )
        fig_resolution.update_layout(height=500, showlegend=False)
        st.plotly_chart(fig_resolution, use_container_width=True)
    
    # AI-powered insights
    st.subheader("🧠 AI-Powered Category Insights")
    if st.button("🔍 Analyze Categories with spaCy"):
        with st.spinner("Analyzing ticket patterns with AI..."):
            insights = analytics.analyze_category_patterns(df)
            
            col1, col2, col3 = st.columns(3)
            with col1:
                st.info(f"**Most Common Pattern**\n{insights.get('common_pattern', 'Login-related issues')}")
            with col2:
                st.info(f"**Automation Potential**\n{insights.get('automation_score', 75)}% of tickets")
            with col3:
                st.info(f"**Similar Categories**\n{insights.get('similar_count', 12)} category clusters found")

def display_automation_tab(df):
    """Display automation analytics"""
    st.subheader("🤖 Automation Analytics & Opportunities")
    
    # Current automation metrics
    col1, col2, col3 = st.columns(3)
    
    automated_df = df[df['uses_automation'] == True]
    manual_df = df[df['uses_automation'] == False]
    
    with col1:
        st.metric("Automated Tickets", len(automated_df))
    with col2:
        st.metric("Manual Tickets", len(manual_df))
    with col3:
        avg_auto_time = automated_df['resolution_time_hours'].mean() if len(automated_df) > 0 else 0
        avg_manual_time = manual_df['resolution_time_hours'].mean() if len(manual_df) > 0 else 0
        time_saved = avg_manual_time - avg_auto_time
        st.metric("Avg Time Saved", f"{time_saved:.1f}h per ticket")
    
    # Automation types breakdown
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Automation Tools Usage")
        if len(automated_df) > 0:
            automation_types = automated_df['automation_type'].value_counts()
            fig_auto_types = px.pie(
                values=automation_types.values,
                names=automation_types.index,
                color_discrete_sequence=['#107c10', '#ffaa44', '#40e0d0']
            )
            st.plotly_chart(fig_auto_types, use_container_width=True)
        else:
            st.info("No automated tickets in current data")
    
    with col2:
        st.subheader("Resolution Time Comparison")
        comparison_data = pd.DataFrame({
            'Type': ['Automated', 'Manual'],
            'Avg Resolution Time (hours)': [avg_auto_time, avg_manual_time]
        })
        fig_comparison = px.bar(
            comparison_data,
            x='Type',
            y='Avg Resolution Time (hours)',
            color='Type',
            color_discrete_map={'Automated': '#107c10', 'Manual': '#d13438'}
        )
        st.plotly_chart(fig_comparison, use_container_width=True)
    
    # AI-powered automation opportunities
    st.subheader("🎯 AI-Powered Automation Opportunities")
    analytics = st.session_state.analytics_engine
    
    if st.button("🔍 Find Automation Opportunities with spaCy"):
        with st.spinner("Analyzing automation potential with AI..."):
            opportunities = analytics.find_automation_opportunities(df)
            
            st.subheader("Top Automation Candidates")
            for i, opp in enumerate(opportunities[:3]):
                with st.expander(f"🔧 Opportunity {i+1}: {opp['category']} ({opp['count']} tickets)"):
                    col1, col2 = st.columns(2)
                    with col1:
                        st.write(f"**Automation Score:** {opp['score']:.1f}/10")
                        st.write(f"**Potential Savings:** ${opp['potential_savings']:,.0f}")
                        st.write(f"**Time Savings:** {opp['time_savings']:.1f} hours")
                    with col2:
                        st.write(f"**Recommended Tool:** {opp['recommended_tool']}")
                        st.write(f"**Implementation Effort:** {opp['implementation_weeks']} weeks")
                        st.write(f"**Pattern Similarity:** {opp['pattern_similarity']:.1f}%")

def display_roi_tab(df):
    """Display ROI and savings analytics"""
    st.subheader("💰 ROI & Savings Analysis")
    
    # Calculate ROI metrics
    total_effort_saved = df['effort_saved_hours'].sum()
    total_cost_saved = df['cost_saved_usd'].sum()
    automated_count = len(df[df['uses_automation'] == True])
    
    # ROI metrics
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Total Time Saved", f"{total_effort_saved:,.0f} hours")
    with col2:
        st.metric("Total Cost Saved", f"${total_cost_saved:,.0f}")
    with col3:
        roi_percentage = (total_cost_saved / max(automated_count * 100, 1)) * 100
        st.metric("ROI", f"{roi_percentage:.0f}%")
    
    # Savings breakdown
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Monthly Savings Trend")
        df_monthly = df.copy()
        df_monthly['month'] = pd.to_datetime(df_monthly['created_date']).dt.to_period('M')
        monthly_savings = df_monthly.groupby('month')['cost_saved_usd'].sum().reset_index()
        monthly_savings['month'] = monthly_savings['month'].astype(str)
        
        fig_savings = px.line(
            monthly_savings,
            x='month',
            y='cost_saved_usd',
            title="Cost Savings Over Time"
        )
        st.plotly_chart(fig_savings, use_container_width=True)
    
    with col2:
        st.subheader("Effort Reduction by Priority")
        effort_by_priority = df.groupby('priority')['effort_saved_hours'].sum().reset_index()
        
        fig_effort = px.bar(
            effort_by_priority,
            x='priority',
            y='effort_saved_hours',
            color='priority',
            color_discrete_map={'P1': '#d13438', 'P2': '#ff8c00', 'P3': '#107c10'}
        )
        st.plotly_chart(fig_effort, use_container_width=True)

def display_trends_tab(df):
    """Display trends and predictions"""
    st.subheader("📈 Trends & AI-Powered Predictions")
    
    # Monthly trends
    df_trends = df.copy()
    df_trends['month'] = pd.to_datetime(df_trends['created_date']).dt.to_period('M')
    
    monthly_trends = df_trends.groupby(['month', 'uses_automation']).size().unstack(fill_value=0)
    monthly_trends.index = monthly_trends.index.astype(str)
    
    fig_trends = go.Figure()
    fig_trends.add_trace(go.Scatter(
        x=monthly_trends.index,
        y=monthly_trends.get(True, [0] * len(monthly_trends)),
        mode='lines+markers',
        name='Automated',
        line=dict(color='#107c10')
    ))
    fig_trends.add_trace(go.Scatter(
        x=monthly_trends.index,
        y=monthly_trends.get(False, [0] * len(monthly_trends)),
        mode='lines+markers',
        name='Manual',
        line=dict(color='#d13438')
    ))
    
    fig_trends.update_layout(
        title="Monthly Ticket Trends: Automated vs Manual",
        xaxis_title="Month",
        yaxis_title="Number of Tickets"
    )
    
    st.plotly_chart(fig_trends, use_container_width=True)
    
    # AI-powered predictions
    st.subheader("🔮 AI-Powered Future Predictions")
    analytics = st.session_state.analytics_engine
    
    if st.button("🧠 Generate Predictions with spaCy"):
        with st.spinner("Generating AI predictions..."):
            predictions = analytics.generate_predictions(df)
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader("📊 Predicted Trends")
                for prediction in predictions['trends']:
                    st.info(f"**{prediction['category']}**: {prediction['prediction']}")
            
            with col2:
                st.subheader("🎯 Automation Recommendations")
                for rec in predictions['recommendations']:
                    st.success(f"**{rec['tool']}**: {rec['description']}")

if __name__ == "__main__":
    main()
