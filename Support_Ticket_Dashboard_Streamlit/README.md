# Support Ticket Analytics Dashboard - Streamlit Version

A modern, AI-powered support ticket analytics dashboard built with **Streamlit**, **pandas**, and **spaCy** for organizations with specific library restrictions.

## 🚀 Features

### 📊 **Interactive Analytics Dashboard**
- Real-time metrics and KPIs
- Interactive charts with Plotly
- Date range filtering
- Responsive design for all devices

### 🧠 **AI-Powered Insights with spaCy**
- Intelligent ticket categorization
- Automated pattern recognition
- Similarity-based automation recommendations
- Predictive analytics for future trends

### 📁 **Flexible Data Sources**
- **File Upload**: CSV and Excel files with intelligent column mapping
- **Demo Data**: Customizable demo data generation
- **Future**: ServiceNow API integration (when requests library is available)

### 🤖 **Automation Analytics**
- Automation opportunity detection
- ROI and cost savings calculations
- Tool-specific recommendations (Type1, Type2, Type3)
- Implementation timeline estimates

## 🛠️ Technology Stack

### **Approved Libraries Only**
- **Streamlit**: Modern web framework for dashboards
- **pandas**: Data manipulation and analysis
- **openpyxl**: Excel file handling
- **spaCy**: Advanced NLP and text analysis
- **Plotly**: Interactive charts and visualizations
- **NumPy**: Numerical computations

## 📦 Installation & Setup

### **Prerequisites**
- Python 3.8 or higher
- pip package manager

### **Quick Start**

1. **Navigate to Streamlit directory**:
   ```bash
   cd Support_Ticket_Dashboard_Streamlit
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Download spaCy model** (if using real spaCy features):
   ```bash
   python -m spacy download en_core_web_sm
   ```

4. **Run the application**:
   ```bash
   streamlit run app.py
   ```

5. **Access the dashboard**:
   Open your browser to `http://localhost:8501`

## 📊 Dashboard Features

### **1. Overview Tab**
- Total tickets and key metrics
- Priority distribution (P1, P2, P3)
- Automation vs manual breakdown
- Real-time KPI cards with trend indicators

### **2. Categories Tab**
- Title and resolution category analysis
- AI-powered category insights
- Pattern recognition with spaCy
- Interactive bar charts and visualizations

### **3. Automation Tab**
- Current automation metrics
- Automation tool usage breakdown
- AI-powered opportunity detection
- Implementation recommendations with ROI

### **4. ROI & Savings Tab**
- Time and cost savings calculations
- Monthly savings trends
- Effort reduction by priority
- ROI percentage calculations

### **5. Trends & Predictions Tab**
- Monthly ticket trends
- AI-powered future predictions
- Automation recommendations
- Trend analysis with spaCy

## 🧠 AI-Powered Features

### **Intelligent Categorization**
```python
# Automatic ticket categorization using spaCy
def categorize_ticket(title, description):
    # Uses spaCy NER and pattern matching
    # Identifies common issue types automatically
    return category_prediction
```

### **Automation Opportunity Detection**
```python
# Find automation candidates using text similarity
def find_automation_opportunities(tickets):
    # Analyzes resolution patterns
    # Calculates automation potential scores
    # Recommends specific automation tools
    return opportunities_list
```

### **Predictive Analytics**
```python
# Generate predictions using spaCy similarity
def generate_predictions(historical_data):
    # Trend analysis and forecasting
    # Pattern-based recommendations
    # Future automation opportunities
    return predictions
```

## 📁 Data Management

### **File Upload Process**
1. **Upload**: Drag & drop or browse for CSV/Excel files
2. **Column Mapping**: Map your columns to required fields
3. **Processing**: Automatic data validation and transformation
4. **Analysis**: Instant dashboard updates with new data

### **Required Data Columns**
- **Title**: Short issue description
- **Description**: Detailed problem description  
- **Resolution Category**: Type of resolution applied
- **Resolution Description**: Detailed resolution notes
- **Priority**: P1 (High), P2 (Medium), P3 (Low)
- **Created Date**: When ticket was created

### **Optional Columns**
- **Uses Automation**: Boolean flag for automated tickets
- **Automation Type**: Type1, Type2, or Type3 automation
- **Resolution Time**: Hours to resolve (auto-calculated if missing)

## 🎯 Automation Tools

### **Type1 Automation**
- **Focus**: Password resets, account unlocks
- **Best For**: Authentication and access issues
- **Implementation**: 2-4 weeks

### **Type2 Automation**  
- **Focus**: System restarts, database repairs
- **Best For**: Infrastructure and performance issues
- **Implementation**: 4-6 weeks

### **Type3 Automation**
- **Focus**: General workflows, integrations
- **Best For**: Complex multi-step processes
- **Implementation**: 6-8 weeks

## 📈 Analytics Capabilities

### **Real-Time Metrics**
- Live dashboard updates
- Interactive filtering
- Drill-down capabilities
- Export functionality

### **AI Insights**
- Pattern recognition in ticket descriptions
- Similarity analysis for automation candidates
- Predictive trend analysis
- Intelligent categorization suggestions

### **ROI Calculations**
- Time savings per automation type
- Cost reduction estimates
- Implementation effort analysis
- Payback period calculations

## 🔧 Customization

### **Adding New Automation Types**
```python
# In analytics.py
self.automation_tools = {
    'Type1 Automation': ['password_reset', 'configuration'],
    'Type2 Automation': ['system_restart', 'database'],
    'Type3 Automation': ['network', 'user_training'],
    'Type4 Automation': ['your_custom_patterns']  # Add new type
}
```

### **Custom Categories**
```python
# In data_processor.py
self.title_categories = [
    "Your Custom Category",
    "Another Category",
    # Add your organization's specific categories
]
```

## 🆚 Comparison with Flask Version

### **Advantages of Streamlit Version**
- ✅ **Simpler Code**: ~300 lines vs 1000+ lines
- ✅ **Better UX**: Built-in responsive design
- ✅ **Faster Development**: No HTML/CSS/JavaScript needed
- ✅ **AI Integration**: Native spaCy integration
- ✅ **Interactive Widgets**: Built-in form controls
- ✅ **Real-time Updates**: Automatic state management

### **Library Compliance**
- ✅ **Approved**: Streamlit, pandas, spaCy, openpyxl
- ❌ **Not Used**: Flask, requests (optional), Chart.js
- ✅ **Enhanced**: Better AI capabilities with spaCy

## 🚀 Future Enhancements

### **When Additional Libraries Become Available**
- **requests**: ServiceNow API integration
- **scikit-learn**: Advanced ML predictions
- **transformers**: Deep learning NLP models

### **Planned Features**
- Real-time ServiceNow integration
- Advanced ML-based predictions
- Custom automation workflow builder
- Multi-tenant support

## 🔍 Troubleshooting

### **Common Issues**

1. **spaCy Model Not Found**:
   ```bash
   python -m spacy download en_core_web_sm
   ```

2. **File Upload Errors**:
   - Check file format (CSV/Excel only)
   - Ensure file size < 200MB
   - Verify column headers are present

3. **Performance Issues**:
   - Reduce data size for large datasets
   - Use date filtering to limit analysis scope
   - Consider data sampling for very large files

## 📞 Support

For questions or issues:
1. Check the troubleshooting section above
2. Review the Streamlit documentation
3. Verify all required libraries are installed
4. Ensure Python version compatibility (3.8+)

---

**Built with ❤️ using approved libraries: Streamlit + pandas + spaCy + Plotly**
