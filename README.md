# Support Ticket Analytics Dashboard

A comprehensive Power BI-style dashboard for analyzing support ticket metrics, automation usage, and ROI calculations. Built with Flask, HTML, CSS, and JavaScript.

## Features

### 📊 **Overview Dashboard**
- Total tickets count and trends
- Automation vs manual ticket distribution
- Average resolution time metrics
- Cost savings calculations
- Priority distribution visualization

### 🏷️ **Category Analysis**
- Title category breakdown with top performers
- Resolution category analysis
- Priority-based ticket distribution
- Category-wise performance metrics

### 🤖 **Automation Analytics**
- Automation usage rates and trends
- Automation tool breakdown (Type1, Type2, Type3 Automation Tools)
- Resolution time comparison (Automated vs Manual)
- Automation opportunity predictions
- Candidate identification for future automation

### 💰 **ROI & Savings**
- Total time and cost savings through automation
- Effort reduction percentages
- Per-ticket savings calculations
- Future projection analysis
- Automation opportunity scoring

### 📈 **Trends & Predictions**
- Resolution category trends over time
- Automation opportunity analysis with scoring
- Future automation predictions based on resolution patterns
- Tool-specific recommendations for automation implementation

## Data Structure

The dashboard analyzes tickets with the following mandatory columns:

- **Title**: Short description categorized into common issue types
- **Description**: Detailed description with auto-generated categories
- **Resolution Category**: Support engineer categorization
- **Resolution Description**: Detailed resolution notes
- **Priority**: P1 (High), P2 (Medium), P3 (Low)
- **Automation Usage**: Tracks which tickets used automation
- **Date Ranges**: Flexible filtering by date ranges

## Technology Stack

- **Backend**: Python Flask
- **Frontend**: HTML5, CSS3, JavaScript (ES6+)
- **Charts**: Chart.js
- **Styling**: Power BI-inspired color scheme and design
- **Data**: JSON-based API with dummy data generation

## Installation & Setup

### Prerequisites
- Python 3.7 or higher
- Modern web browser (Chrome, Firefox, Safari, Edge)

### Quick Start

1. **Clone or Download** the project to your desired location

2. **Run the startup script** (Windows):
   ```bash
   start.bat
   ```

3. **Manual Setup** (if needed):
   ```bash
   # Create virtual environment
   python -m venv venv
   
   # Activate virtual environment
   # Windows:
   venv\Scripts\activate
   # macOS/Linux:
   source venv/bin/activate
   
   # Install dependencies
   pip install -r requirements.txt
   
   # Run the application
   python app.py
   ```

4. **Access the Dashboard**:
   Open your browser and navigate to: `http://localhost:5000`

## Usage Guide

### Navigation
- Use the top navigation tabs to switch between different views
- **Keyboard Shortcuts**: Ctrl+1 through Ctrl+5 for quick tab switching

### Date Filtering
- Use the date range picker in the header to filter data
- Click "Apply Filter" to update all charts and metrics
- Click "Reset" to return to default 3-month view

### Interactive Features
- **Responsive Design**: Works on desktop, tablet, and mobile devices
- **Real-time Updates**: All metrics update when date filters are applied
- **Hover Effects**: Charts show detailed information on hover
- **Loading States**: Visual feedback during data loading

## Data Generation

The application includes a sophisticated dummy data generator that creates:

- **500 sample tickets** spanning the last 6 months
- **Realistic distributions**: 10% P1, 30% P2, 60% P3 priorities
- **Automation simulation**: 25% of tickets use automation tools (Type1, Type2, Type3)
- **Time-based patterns**: Realistic resolution times based on priority and automation
- **Cost calculations**: Automated savings and ROI metrics

## API Endpoints

- `GET /api/tickets` - Retrieve all tickets with optional date filtering
- `GET /api/analytics/priority` - Priority distribution data
- `GET /api/analytics/categories` - Category breakdown analysis
- `GET /api/analytics/automation` - Automation usage statistics
- `GET /api/analytics/roi` - ROI and savings calculations
- `GET /api/analytics/trends` - Time-based trend analysis

## Customization

### Adding Real Data
Replace the dummy data generation in `app.py` with your actual data source:

```python
# Replace the generate_dummy_tickets() function
# with your database connection or API integration
def load_real_tickets():
    # Your data loading logic here
    return tickets_from_database
```

### Styling Customization
Modify `static/styles.css` to match your organization's branding:

```css
:root {
    --primary-blue: #your-primary-color;
    --secondary-blue: #your-secondary-color;
    /* Update other color variables */
}
```

### Adding New Metrics
Extend the dashboard by:
1. Adding new API endpoints in `app.py`
2. Creating new chart functions in `static/dashboard.js`
3. Adding HTML elements in `templates/dashboard.html`

## Performance Considerations

- **Efficient Data Loading**: Parallel API calls for faster loading
- **Chart Optimization**: Proper chart destruction and recreation
- **Responsive Design**: Optimized for various screen sizes
- **Memory Management**: Proper cleanup of chart instances

## Browser Compatibility

- Chrome 80+
- Firefox 75+
- Safari 13+
- Edge 80+

## Troubleshooting

### Common Issues

1. **Port 5000 already in use**:
   ```bash
   # Change port in app.py
   app.run(debug=True, host='0.0.0.0', port=5001)
   ```

2. **Charts not displaying**:
   - Check browser console for JavaScript errors
   - Ensure Chart.js is loading properly
   - Verify API endpoints are responding

3. **Styling issues**:
   - Clear browser cache
   - Check CSS file is loading correctly
   - Verify static file serving

### Development Mode

For development with auto-reload:
```bash
export FLASK_ENV=development  # Linux/macOS
set FLASK_ENV=development     # Windows
python app.py
```

## Future Enhancements

- **Database Integration**: Connect to real ticket systems
- **User Authentication**: Add login and role-based access
- **Export Features**: PDF/Excel export capabilities
- **Advanced Filtering**: Multi-dimensional filtering options
- **Real-time Updates**: WebSocket integration for live data
- **Machine Learning**: Predictive analytics for automation opportunities

## License

This project is open source and available under the MIT License.

## Support

For questions or issues:
1. Check the troubleshooting section above
2. Review the browser console for error messages
3. Ensure all dependencies are properly installed
4. Verify Python version compatibility

---

**Built with ❤️ for better support ticket analytics**
