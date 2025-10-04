from flask import Flask, render_template, jsonify, request, session
from werkzeug.utils import secure_filename
from datetime import datetime, timedelta
import random
import json
import pandas as pd
import requests
from requests.auth import HTTPBasicAuth
import os
from dotenv import load_dotenv
import io

# Load environment variables
load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv('SECRET_KEY', 'your-secret-key-change-in-production')

# Configuration
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'csv', 'xlsx', 'xls'}
MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max file size

# Create upload directory if it doesn't exist
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = MAX_CONTENT_LENGTH

# Global data storage (in production, use a database)
CURRENT_DATA_SOURCE = 'dummy'
TICKETS_DATA = []

# Required column mapping
REQUIRED_COLUMNS = {
    'title': 'Title',
    'description': 'Description', 
    'resolution_category': 'Resolution Category',
    'resolution_description': 'Resolution Description',
    'priority': 'Priority',
    'created_date': 'Created Date',
    'resolved_date': 'Resolved Date',
    'uses_automation': 'Uses Automation',
    'automation_type': 'Automation Type'
}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def validate_and_process_data(df, column_mapping):
    """Validate and process uploaded data according to required schema"""
    try:
        processed_tickets = []
        
        for index, row in df.iterrows():
            # Map columns according to user mapping
            ticket = {}
            
            for required_col, mapped_col in column_mapping.items():
                if mapped_col and mapped_col in df.columns:
                    value = row[mapped_col]
                    
                    # Handle different data types and formats
                    if required_col in ['created_date', 'resolved_date']:
                        if pd.notna(value):
                            try:
                                # Try to parse date
                                date_val = pd.to_datetime(value)
                                ticket[required_col] = date_val.strftime('%Y-%m-%d')
                            except:
                                ticket[required_col] = datetime.now().strftime('%Y-%m-%d')
                        else:
                            ticket[required_col] = datetime.now().strftime('%Y-%m-%d')
                    
                    elif required_col == 'uses_automation':
                        # Convert to boolean
                        if pd.notna(value):
                            ticket[required_col] = str(value).lower() in ['true', '1', 'yes', 'y']
                        else:
                            ticket[required_col] = False
                    
                    elif required_col == 'priority':
                        # Normalize priority values
                        if pd.notna(value):
                            priority_str = str(value).upper()
                            if any(p in priority_str for p in ['P1', 'HIGH', '1']):
                                ticket[required_col] = 'P1'
                            elif any(p in priority_str for p in ['P2', 'MEDIUM', '2']):
                                ticket[required_col] = 'P2'
                            else:
                                ticket[required_col] = 'P3'
                        else:
                            ticket[required_col] = 'P3'
                    
                    else:
                        # String fields
                        ticket[required_col] = str(value) if pd.notna(value) else ''
                else:
                    # Set default values for missing columns
                    if required_col == 'uses_automation':
                        ticket[required_col] = False
                    elif required_col == 'priority':
                        ticket[required_col] = 'P3'
                    elif required_col in ['created_date', 'resolved_date']:
                        ticket[required_col] = datetime.now().strftime('%Y-%m-%d')
                    else:
                        ticket[required_col] = ''
            
            # Add additional calculated fields
            ticket['id'] = f"TKT-{1000 + index}"
            
            # Calculate resolution time
            try:
                created = datetime.strptime(ticket['created_date'], '%Y-%m-%d')
                resolved = datetime.strptime(ticket['resolved_date'], '%Y-%m-%d')
                ticket['resolution_time_hours'] = max(1, (resolved - created).total_seconds() / 3600)
            except:
                ticket['resolution_time_hours'] = random.randint(1, 24)
            
            # Add cost and effort savings for automated tickets
            if ticket['uses_automation']:
                ticket['effort_saved_hours'] = random.randint(1, 3)
                ticket['cost_saved_usd'] = random.randint(50, 200)
            else:
                ticket['effort_saved_hours'] = 0
                ticket['cost_saved_usd'] = 0
            
            processed_tickets.append(ticket)
        
        return processed_tickets, None
        
    except Exception as e:
        return None, str(e)

# Dummy data generation
def generate_dummy_tickets():
    """Generate dummy ticket data with all required columns"""
    
    title_categories = [
        "Login Issues", "Password Reset", "Account Access", "Performance Issues",
        "Feature Request", "Bug Report", "Integration Issues", "Data Sync Problems",
        "UI/UX Issues", "API Errors", "Database Connection", "Email Notifications",
        "Payment Processing", "Security Concerns", "Mobile App Issues"
    ]
    
    description_categories = [
        "Authentication Problems", "System Performance", "User Interface",
        "Data Management", "Third-party Integration", "Network Connectivity",
        "Configuration Issues", "Hardware Problems", "Software Bugs",
        "User Training", "Security Vulnerabilities", "Backup & Recovery"
    ]
    
    resolution_categories = [
        "Configuration Fix", "Password Reset", "Account Unlock", "Bug Fix",
        "Feature Enhancement", "System Restart", "Database Repair", "Network Fix",
        "User Training", "Hardware Replacement", "Software Update", "Security Patch",
        "Integration Fix", "Performance Optimization", "Other"
    ]
    
    automation_types = ["Type1 Automation", "Type2 Automation", "Type3 Automation"]
    
    tickets = []
    
    # Generate 500 tickets over the last 6 months
    start_date = datetime.now() - timedelta(days=180)
    
    for i in range(500):
        # Random date within last 6 months
        random_days = random.randint(0, 180)
        ticket_date = start_date + timedelta(days=random_days)
        
        # Determine if ticket uses automation (30% chance)
        uses_automation = random.choice([True, False, False, False])  # 25% automation
        automation_type = random.choice(automation_types) if uses_automation else None
        
        # Priority distribution: 10% P1, 30% P2, 60% P3
        priority_weights = [0.1, 0.3, 0.6]
        priority = random.choices(["P1", "P2", "P3"], weights=priority_weights)[0]
        
        # Resolution time based on priority and automation
        if uses_automation:
            resolution_hours = random.randint(1, 4)  # Automated tickets resolve faster
        else:
            if priority == "P1":
                resolution_hours = random.randint(2, 8)
            elif priority == "P2":
                resolution_hours = random.randint(4, 24)
            else:
                resolution_hours = random.randint(8, 72)
        
        ticket = {
            "id": f"TKT-{1000 + i}",
            "title": random.choice(title_categories),
            "description": random.choice(description_categories),
            "resolution_category": random.choice(resolution_categories),
            "resolution_description": f"Resolved {random.choice(resolution_categories).lower()} issue through {'automated process' if uses_automation else 'manual intervention'}",
            "priority": priority,
            "created_date": ticket_date.strftime("%Y-%m-%d"),
            "resolved_date": (ticket_date + timedelta(hours=resolution_hours)).strftime("%Y-%m-%d"),
            "uses_automation": uses_automation,
            "automation_type": automation_type,
            "resolution_time_hours": resolution_hours,
            "effort_saved_hours": random.randint(1, 3) if uses_automation else 0,
            "cost_saved_usd": random.randint(50, 200) if uses_automation else 0
        }
        
        tickets.append(ticket)
    
    return tickets

# Initialize with dummy data
TICKETS_DATA = generate_dummy_tickets()

def get_current_tickets():
    """Get current tickets based on data source"""
    return TICKETS_DATA

@app.route('/')
def dashboard():
    """Main dashboard page"""
    return render_template('dashboard.html')

@app.route('/api/tickets')
def get_tickets():
    """Get all tickets with optional date filtering"""
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    
    filtered_tickets = get_current_tickets()
    
    if start_date and end_date:
        filtered_tickets = [
            ticket for ticket in get_current_tickets()
            if start_date <= ticket['created_date'] <= end_date
        ]
    
    return jsonify(filtered_tickets)

@app.route('/api/analytics/priority')
def priority_analytics():
    """Get priority-based analytics"""
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    
    filtered_tickets = get_current_tickets()
    if start_date and end_date:
        filtered_tickets = [
            ticket for ticket in get_current_tickets()
            if start_date <= ticket['created_date'] <= end_date
        ]
    
    priority_counts = {}
    for ticket in filtered_tickets:
        priority = ticket['priority']
        priority_counts[priority] = priority_counts.get(priority, 0) + 1
    
    return jsonify(priority_counts)

@app.route('/api/analytics/categories')
def category_analytics():
    """Get category-based analytics"""
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    
    filtered_tickets = get_current_tickets()
    if start_date and end_date:
        filtered_tickets = [
            ticket for ticket in get_current_tickets()
            if start_date <= ticket['created_date'] <= end_date
        ]
    
    title_counts = {}
    resolution_counts = {}
    
    for ticket in filtered_tickets:
        # Title categories
        title = ticket['title']
        title_counts[title] = title_counts.get(title, 0) + 1
        
        # Resolution categories
        resolution = ticket['resolution_category']
        resolution_counts[resolution] = resolution_counts.get(resolution, 0) + 1
    
    return jsonify({
        'title_categories': title_counts,
        'resolution_categories': resolution_counts
    })

@app.route('/api/analytics/automation')
def automation_analytics():
    """Get automation usage analytics"""
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    
    filtered_tickets = get_current_tickets()
    if start_date and end_date:
        filtered_tickets = [
            ticket for ticket in get_current_tickets()
            if start_date <= ticket['created_date'] <= end_date
        ]
    
    automated_count = sum(1 for ticket in filtered_tickets if ticket['uses_automation'])
    manual_count = len(filtered_tickets) - automated_count
    
    # Automation type breakdown
    automation_types = {}
    for ticket in filtered_tickets:
        if ticket['uses_automation'] and ticket['automation_type']:
            auto_type = ticket['automation_type']
            automation_types[auto_type] = automation_types.get(auto_type, 0) + 1
    
    return jsonify({
        'automated': automated_count,
        'manual': manual_count,
        'automation_types': automation_types
    })

@app.route('/api/analytics/roi')
def roi_analytics():
    """Get ROI and savings analytics"""
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    
    filtered_tickets = get_current_tickets()
    if start_date and end_date:
        filtered_tickets = [
            ticket for ticket in get_current_tickets()
            if start_date <= ticket['created_date'] <= end_date
        ]
    
    total_effort_saved = sum(ticket['effort_saved_hours'] for ticket in filtered_tickets)
    total_cost_saved = sum(ticket['cost_saved_usd'] for ticket in filtered_tickets)
    
    automated_tickets = [t for t in filtered_tickets if t['uses_automation']]
    manual_tickets = [t for t in filtered_tickets if not t['uses_automation']]
    
    avg_resolution_time_automated = (
        sum(t['resolution_time_hours'] for t in automated_tickets) / len(automated_tickets)
        if automated_tickets else 0
    )
    
    avg_resolution_time_manual = (
        sum(t['resolution_time_hours'] for t in manual_tickets) / len(manual_tickets)
        if manual_tickets else 0
    )
    
    # Calculate potential automation candidates
    # Tickets that could benefit from tool-based automation
    automation_candidates = [
        t for t in manual_tickets 
        if t['resolution_category'] in ['Configuration Fix', 'System Restart', 'Database Repair']
        or t['title'] in ['Login Issues', 'Performance Issues', 'Integration Issues']
    ]
    
    return jsonify({
        'total_effort_saved_hours': total_effort_saved,
        'total_cost_saved_usd': total_cost_saved,
        'avg_resolution_time_automated': round(avg_resolution_time_automated, 2),
        'avg_resolution_time_manual': round(avg_resolution_time_manual, 2),
        'automation_candidates_count': len(automation_candidates),
        'potential_savings_hours': len(automation_candidates) * 2,  # Estimated 2 hours saved per ticket
        'potential_savings_usd': len(automation_candidates) * 100   # Estimated $100 saved per ticket
    })

@app.route('/api/analytics/trends')
def trends_analytics():
    """Get resolution category trends and automation predictions"""
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    
    filtered_tickets = get_current_tickets()
    if start_date and end_date:
        filtered_tickets = [
            ticket for ticket in get_current_tickets()
            if start_date <= ticket['created_date'] <= end_date
        ]
    
    # Group tickets by month for resolution categories
    monthly_data = {}
    resolution_trends = {}
    
    for ticket in filtered_tickets:
        month_key = ticket['created_date'][:7]  # YYYY-MM format
        resolution_category = ticket['resolution_category']
        
        if month_key not in monthly_data:
            monthly_data[month_key] = {
                'total': 0,
                'automated': 0,
                'manual': 0
            }
        
        if month_key not in resolution_trends:
            resolution_trends[month_key] = {}
        
        if resolution_category not in resolution_trends[month_key]:
            resolution_trends[month_key][resolution_category] = 0
        
        monthly_data[month_key]['total'] += 1
        resolution_trends[month_key][resolution_category] += 1
        
        if ticket['uses_automation']:
            monthly_data[month_key]['automated'] += 1
        else:
            monthly_data[month_key]['manual'] += 1
    
    return jsonify({
        'monthly_totals': monthly_data,
        'resolution_trends': resolution_trends
    })

@app.route('/api/analytics/predictions')
def predictions_analytics():
    """Get automation predictions based on resolution patterns"""
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    
    filtered_tickets = get_current_tickets()
    if start_date and end_date:
        filtered_tickets = [
            ticket for ticket in get_current_tickets()
            if start_date <= ticket['created_date'] <= end_date
        ]
    
    # Analyze resolution patterns for automation opportunities
    resolution_analysis = {}
    manual_tickets = [t for t in filtered_tickets if not t['uses_automation']]
    
    for ticket in manual_tickets:
        resolution_cat = ticket['resolution_category']
        if resolution_cat not in resolution_analysis:
            resolution_analysis[resolution_cat] = {
                'count': 0,
                'total_time': 0,
                'avg_time': 0,
                'automation_potential': 0
            }
        
        resolution_analysis[resolution_cat]['count'] += 1
        resolution_analysis[resolution_cat]['total_time'] += ticket['resolution_time_hours']
    
    # Calculate automation potential scores
    for category, data in resolution_analysis.items():
        data['avg_time'] = data['total_time'] / data['count'] if data['count'] > 0 else 0
        
        # Higher potential for categories with:
        # 1. High volume (more tickets)
        # 2. Consistent resolution times
        # 3. Specific patterns (Configuration Fix, System Restart, etc.)
        volume_score = min(data['count'] / 10, 10)  # Max 10 points for volume
        
        if category in ['Configuration Fix', 'System Restart', 'Database Repair', 'Password Reset']:
            pattern_score = 8  # High automation potential
        elif category in ['Bug Fix', 'Performance Optimization', 'Network Fix']:
            pattern_score = 6  # Medium automation potential
        else:
            pattern_score = 3  # Lower automation potential
        
        data['automation_potential'] = (volume_score + pattern_score) / 2
    
    # Sort by automation potential
    sorted_opportunities = sorted(
        resolution_analysis.items(), 
        key=lambda x: x[1]['automation_potential'], 
        reverse=True
    )[:5]  # Top 5 opportunities
    
    return jsonify({
        'top_opportunities': dict(sorted_opportunities),
        'total_manual_tickets': len(manual_tickets),
        'categories_analyzed': len(resolution_analysis)
    })

# Data Management Endpoints

@app.route('/api/data/upload', methods=['POST'])
def upload_data():
    """Handle file upload and column mapping"""
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if not allowed_file(file.filename):
            return jsonify({'error': 'Invalid file type. Please upload CSV or Excel files.'}), 400
        
        # Read the file
        if file.filename.endswith('.csv'):
            df = pd.read_csv(file)
        else:
            df = pd.read_excel(file)
        
        # Return column information for mapping
        columns = df.columns.tolist()
        sample_data = df.head(3).to_dict('records')
        
        return jsonify({
            'columns': columns,
            'sample_data': sample_data,
            'row_count': len(df),
            'required_columns': REQUIRED_COLUMNS
        })
        
    except Exception as e:
        return jsonify({'error': f'Error processing file: {str(e)}'}), 500

@app.route('/api/data/process', methods=['POST'])
def process_uploaded_data():
    """Process uploaded data with column mapping"""
    global TICKETS_DATA, CURRENT_DATA_SOURCE
    
    try:
        data = request.get_json()
        file_data = data.get('file_data')
        column_mapping = data.get('column_mapping', {})
        
        if not file_data:
            return jsonify({'error': 'No file data provided'}), 400
        
        # Convert file data back to DataFrame
        df = pd.DataFrame(file_data)
        
        # Process and validate data
        processed_tickets, error = validate_and_process_data(df, column_mapping)
        
        if error:
            return jsonify({'error': f'Data processing error: {error}'}), 400
        
        # Update global data
        TICKETS_DATA = processed_tickets
        CURRENT_DATA_SOURCE = 'upload'
        
        return jsonify({
            'success': True,
            'message': f'Successfully processed {len(processed_tickets)} tickets',
            'ticket_count': len(processed_tickets)
        })
        
    except Exception as e:
        return jsonify({'error': f'Error processing data: {str(e)}'}), 500

@app.route('/api/data/servicenow/test', methods=['POST'])
def test_servicenow_connection():
    """Test ServiceNow connection"""
    try:
        data = request.get_json()
        instance_url = data.get('instance_url', '').rstrip('/')
        username = data.get('username')
        password = data.get('password')
        table = data.get('table', 'incident')
        
        if not all([instance_url, username, password]):
            return jsonify({'error': 'Missing required connection parameters'}), 400
        
        # Test connection with a simple query
        url = f"{instance_url}/api/now/table/{table}"
        params = {'sysparm_limit': 1}
        
        response = requests.get(
            url,
            auth=HTTPBasicAuth(username, password),
            params=params,
            headers={'Accept': 'application/json'},
            timeout=10
        )
        
        if response.status_code == 200:
            return jsonify({
                'success': True,
                'message': 'Connection successful',
                'instance': instance_url,
                'table': table
            })
        else:
            return jsonify({
                'error': f'Connection failed: HTTP {response.status_code}',
                'details': response.text
            }), 400
            
    except requests.exceptions.Timeout:
        return jsonify({'error': 'Connection timeout. Please check your instance URL.'}), 400
    except requests.exceptions.ConnectionError:
        return jsonify({'error': 'Connection error. Please check your instance URL and network.'}), 400
    except Exception as e:
        return jsonify({'error': f'Connection test failed: {str(e)}'}), 500

@app.route('/api/data/servicenow/fetch', methods=['POST'])
def fetch_servicenow_data():
    """Fetch data from ServiceNow"""
    global TICKETS_DATA, CURRENT_DATA_SOURCE
    
    try:
        data = request.get_json()
        instance_url = data.get('instance_url', '').rstrip('/')
        username = data.get('username')
        password = data.get('password')
        table = data.get('table', 'incident')
        query = data.get('query', '')
        column_mapping = data.get('column_mapping', {})
        
        if not all([instance_url, username, password]):
            return jsonify({'error': 'Missing required connection parameters'}), 400
        
        # Fetch data from ServiceNow
        url = f"{instance_url}/api/now/table/{table}"
        params = {
            'sysparm_limit': 1000,  # Adjust as needed
            'sysparm_display_value': 'true'
        }
        
        if query:
            params['sysparm_query'] = query
        
        response = requests.get(
            url,
            auth=HTTPBasicAuth(username, password),
            params=params,
            headers={'Accept': 'application/json'},
            timeout=30
        )
        
        if response.status_code != 200:
            return jsonify({
                'error': f'Failed to fetch data: HTTP {response.status_code}',
                'details': response.text
            }), 400
        
        snow_data = response.json().get('result', [])
        
        if not snow_data:
            return jsonify({'error': 'No data returned from ServiceNow'}), 400
        
        # Convert ServiceNow data to DataFrame
        df = pd.DataFrame(snow_data)
        
        # Process and validate data
        processed_tickets, error = validate_and_process_data(df, column_mapping)
        
        if error:
            return jsonify({'error': f'Data processing error: {error}'}), 400
        
        # Update global data
        TICKETS_DATA = processed_tickets
        CURRENT_DATA_SOURCE = 'servicenow'
        
        return jsonify({
            'success': True,
            'message': f'Successfully fetched {len(processed_tickets)} tickets from ServiceNow',
            'ticket_count': len(processed_tickets),
            'source_records': len(snow_data)
        })
        
    except requests.exceptions.Timeout:
        return jsonify({'error': 'Request timeout. Try reducing the data range or adding filters.'}), 400
    except Exception as e:
        return jsonify({'error': f'Error fetching ServiceNow data: {str(e)}'}), 500

@app.route('/api/data/servicenow/fields', methods=['POST'])
def get_servicenow_fields():
    """Get available fields from ServiceNow table"""
    try:
        data = request.get_json()
        instance_url = data.get('instance_url', '').rstrip('/')
        username = data.get('username')
        password = data.get('password')
        table = data.get('table', 'incident')
        
        # Get table schema
        url = f"{instance_url}/api/now/table/sys_dictionary"
        params = {
            'sysparm_query': f'name={table}',
            'sysparm_fields': 'element,column_label',
            'sysparm_limit': 100
        }
        
        response = requests.get(
            url,
            auth=HTTPBasicAuth(username, password),
            params=params,
            headers={'Accept': 'application/json'},
            timeout=10
        )
        
        if response.status_code == 200:
            fields_data = response.json().get('result', [])
            fields = {field['element']: field.get('column_label', field['element']) 
                     for field in fields_data if field.get('element')}
            
            return jsonify({
                'success': True,
                'fields': fields,
                'required_columns': REQUIRED_COLUMNS
            })
        else:
            return jsonify({'error': f'Failed to get fields: HTTP {response.status_code}'}), 400
            
    except Exception as e:
        return jsonify({'error': f'Error getting ServiceNow fields: {str(e)}'}), 500

@app.route('/api/data/generate', methods=['POST'])
def generate_demo_data():
    """Generate new demo data"""
    global TICKETS_DATA, CURRENT_DATA_SOURCE
    
    try:
        data = request.get_json()
        ticket_count = int(data.get('ticket_count', 500))
        months = int(data.get('months', 6))
        automation_rate = float(data.get('automation_rate', 25)) / 100
        
        # Validate inputs
        ticket_count = max(100, min(2000, ticket_count))
        months = max(1, min(24, months))
        automation_rate = max(0, min(1, automation_rate))
        
        # Generate new dummy data with custom parameters
        TICKETS_DATA = generate_dummy_tickets_custom(ticket_count, months, automation_rate)
        CURRENT_DATA_SOURCE = 'dummy'
        
        return jsonify({
            'success': True,
            'message': f'Generated {len(TICKETS_DATA)} demo tickets',
            'ticket_count': len(TICKETS_DATA)
        })
        
    except Exception as e:
        return jsonify({'error': f'Error generating demo data: {str(e)}'}), 500

@app.route('/api/data/status')
def get_data_status():
    """Get current data status"""
    tickets = get_current_tickets()
    
    if tickets:
        dates = [ticket['created_date'] for ticket in tickets]
        min_date = min(dates)
        max_date = max(dates)
        date_range = f"{min_date} to {max_date}"
    else:
        date_range = "No data"
    
    return jsonify({
        'total_records': len(tickets),
        'data_source': CURRENT_DATA_SOURCE,
        'last_updated': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'date_range': date_range
    })

def generate_dummy_tickets_custom(count=500, months=6, automation_rate=0.25):
    """Generate dummy tickets with custom parameters"""
    # Similar to original function but with custom parameters
    # This is a simplified version - you can expand it
    tickets = []
    
    title_categories = [
        "Login Issues", "Password Reset", "Account Access", "Performance Issues",
        "Feature Request", "Bug Report", "Integration Issues", "Data Sync Problems",
        "UI/UX Issues", "API Errors", "Database Connection", "Email Notifications",
        "Payment Processing", "Security Concerns", "Mobile App Issues"
    ]
    
    resolution_categories = [
        "Configuration Fix", "Password Reset", "Account Unlock", "Bug Fix",
        "Feature Enhancement", "System Restart", "Database Repair", "Network Fix",
        "User Training", "Hardware Replacement", "Software Update", "Security Patch",
        "Integration Fix", "Performance Optimization", "Other"
    ]
    
    automation_types = ["Type1 Automation", "Type2 Automation", "Type3 Automation"]
    
    start_date = datetime.now() - timedelta(days=months * 30)
    
    for i in range(count):
        random_days = random.randint(0, months * 30)
        ticket_date = start_date + timedelta(days=random_days)
        
        uses_automation = random.random() < automation_rate
        automation_type = random.choice(automation_types) if uses_automation else None
        
        priority_weights = [0.1, 0.3, 0.6]
        priority = random.choices(["P1", "P2", "P3"], weights=priority_weights)[0]
        
        if uses_automation:
            resolution_hours = random.randint(1, 4)
        else:
            if priority == "P1":
                resolution_hours = random.randint(2, 8)
            elif priority == "P2":
                resolution_hours = random.randint(4, 24)
            else:
                resolution_hours = random.randint(8, 72)
        
        ticket = {
            "id": f"TKT-{1000 + i}",
            "title": random.choice(title_categories),
            "description": f"Description for {random.choice(title_categories)}",
            "resolution_category": random.choice(resolution_categories),
            "resolution_description": f"Resolved {random.choice(resolution_categories).lower()} issue",
            "priority": priority,
            "created_date": ticket_date.strftime("%Y-%m-%d"),
            "resolved_date": (ticket_date + timedelta(hours=resolution_hours)).strftime("%Y-%m-%d"),
            "uses_automation": uses_automation,
            "automation_type": automation_type,
            "resolution_time_hours": resolution_hours,
            "effort_saved_hours": random.randint(1, 3) if uses_automation else 0,
            "cost_saved_usd": random.randint(50, 200) if uses_automation else 0
        }
        
        tickets.append(ticket)
    
    return tickets

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
