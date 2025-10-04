import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

class DataProcessor:
    """Handle data processing, validation, and transformation"""
    
    def __init__(self):
        self.required_columns = {
            'title': 'Title',
            'description': 'Description',
            'resolution_category': 'Resolution Category',
            'resolution_description': 'Resolution Description',
            'priority': 'Priority',
            'created_date': 'Created Date'
        }
        
        # Predefined categories for demo data
        self.title_categories = [
            "Login Issues", "Password Reset", "Account Access", "Performance Issues",
            "Feature Request", "Bug Report", "Integration Issues", "Data Sync Problems",
            "UI/UX Issues", "API Errors", "Database Connection", "Email Notifications",
            "Payment Processing", "Security Concerns", "Mobile App Issues"
        ]
        
        self.description_categories = [
            "Authentication Problems", "System Performance", "User Interface",
            "Data Management", "Third-party Integration", "Network Connectivity",
            "Configuration Issues", "Hardware Problems", "Software Bugs",
            "User Training", "Security Vulnerabilities", "Backup & Recovery"
        ]
        
        self.resolution_categories = [
            "Configuration Fix", "Password Reset", "Account Unlock", "Bug Fix",
            "Feature Enhancement", "System Restart", "Database Repair", "Network Fix",
            "User Training", "Hardware Replacement", "Software Update", "Security Patch",
            "Integration Fix", "Performance Optimization", "Other"
        ]
        
        self.automation_types = ["Type1 Automation", "Type2 Automation", "Type3 Automation"]
    
    def process_uploaded_data(self, df, column_mapping):
        """Process uploaded data with column mapping"""
        try:
            processed_data = []
            
            for index, row in df.iterrows():
                ticket = {}
                
                # Map columns according to user mapping
                for required_col, mapped_col in column_mapping.items():
                    if mapped_col and mapped_col in df.columns:
                        value = row[mapped_col]
                        ticket[required_col] = self._clean_value(value, required_col)
                    else:
                        ticket[required_col] = self._get_default_value(required_col)
                
                # Add calculated fields
                ticket['id'] = f"TKT-{1000 + index}"
                ticket = self._add_calculated_fields(ticket)
                
                processed_data.append(ticket)
            
            return pd.DataFrame(processed_data)
            
        except Exception as e:
            print(f"Error processing data: {e}")
            return None
    
    def generate_demo_data(self, count=500, months=6, automation_rate=0.25):
        """Generate realistic demo data"""
        tickets = []
        start_date = datetime.now() - timedelta(days=months * 30)
        
        for i in range(count):
            # Random date within the specified period
            random_days = random.randint(0, months * 30)
            ticket_date = start_date + timedelta(days=random_days)
            
            # Determine automation usage
            uses_automation = random.random() < automation_rate
            automation_type = random.choice(self.automation_types) if uses_automation else ""
            
            # Priority distribution: 10% P1, 30% P2, 60% P3
            priority_rand = random.random()
            if priority_rand < 0.1:
                priority = "P1"
            elif priority_rand < 0.4:
                priority = "P2"
            else:
                priority = "P3"
            
            # Resolution time based on priority and automation
            if uses_automation:
                resolution_hours = random.randint(1, 4)
            else:
                if priority == "P1":
                    resolution_hours = random.randint(2, 8)
                elif priority == "P2":
                    resolution_hours = random.randint(4, 24)
                else:
                    resolution_hours = random.randint(8, 72)
            
            # Create ticket with simple data
            ticket = {
                "id": f"TKT-{1000 + i}",
                "title": random.choice(self.title_categories),
                "description": random.choice(self.description_categories),
                "resolution_category": random.choice(self.resolution_categories),
                "resolution_description": f"Resolved {random.choice(self.resolution_categories).lower()} issue",
                "priority": priority,
                "created_date": ticket_date.strftime("%Y-%m-%d"),
                "resolved_date": (ticket_date + timedelta(hours=resolution_hours)).strftime("%Y-%m-%d"),
                "uses_automation": uses_automation,
                "automation_type": automation_type,
                "resolution_time_hours": float(resolution_hours),
                "effort_saved_hours": float(random.randint(1, 3)) if uses_automation else 0.0,
                "cost_saved_usd": float(random.randint(50, 200)) if uses_automation else 0.0
            }
            
            tickets.append(ticket)
        
        # Create DataFrame with explicit data types to avoid recursion
        df = pd.DataFrame(tickets)
        
        # Ensure proper data types
        df['resolution_time_hours'] = pd.to_numeric(df['resolution_time_hours'], errors='coerce')
        df['effort_saved_hours'] = pd.to_numeric(df['effort_saved_hours'], errors='coerce')
        df['cost_saved_usd'] = pd.to_numeric(df['cost_saved_usd'], errors='coerce')
        df['uses_automation'] = df['uses_automation'].astype(bool)
        
        return df
    
    def _clean_value(self, value, field_type):
        """Clean and validate field values"""
        if pd.isna(value):
            return self._get_default_value(field_type)
        
        if field_type in ['created_date', 'resolved_date']:
            try:
                return pd.to_datetime(value).strftime('%Y-%m-%d')
            except:
                return datetime.now().strftime('%Y-%m-%d')
        
        elif field_type == 'uses_automation':
            return str(value).lower() in ['true', '1', 'yes', 'y']
        
        elif field_type == 'priority':
            priority_str = str(value).upper()
            if any(p in priority_str for p in ['P1', 'HIGH', '1']):
                return 'P1'
            elif any(p in priority_str for p in ['P2', 'MEDIUM', '2']):
                return 'P2'
            else:
                return 'P3'
        
        else:
            return str(value) if value else ''
    
    def _get_default_value(self, field_type):
        """Get default value for missing fields"""
        defaults = {
            'uses_automation': False,
            'priority': 'P3',
            'created_date': datetime.now().strftime('%Y-%m-%d'),
            'resolved_date': datetime.now().strftime('%Y-%m-%d'),
            'title': 'Unknown Issue',
            'description': 'No description provided',
            'resolution_category': 'Other',
            'resolution_description': 'Resolved manually'
        }
        return defaults.get(field_type, '')
    
    def _add_calculated_fields(self, ticket):
        """Add calculated fields to ticket"""
        try:
            created = datetime.strptime(ticket['created_date'], '%Y-%m-%d')
            resolved = datetime.strptime(ticket.get('resolved_date', ticket['created_date']), '%Y-%m-%d')
            ticket['resolution_time_hours'] = max(1, (resolved - created).total_seconds() / 3600)
        except:
            ticket['resolution_time_hours'] = random.randint(1, 24)
        
        # Add automation-related fields
        if ticket.get('uses_automation', False):
            ticket['automation_type'] = ticket.get('automation_type') or random.choice(self.automation_types)
            ticket['effort_saved_hours'] = random.randint(1, 3)
            ticket['cost_saved_usd'] = random.randint(50, 200)
        else:
            ticket['automation_type'] = None
            ticket['effort_saved_hours'] = 0
            ticket['cost_saved_usd'] = 0
        
        return ticket
    
    def _generate_resolution_description(self):
        """Generate realistic resolution descriptions"""
        templates = [
            "Resolved by restarting the service",
            "Fixed authentication issue",
            "Resolved performance problem",
            "Fixed integration issue",
            "Applied security patches",
            "Fixed UI issue",
            "Resolved network problem",
            "Fixed data sync issue",
            "Provided user training",
            "Fixed bug with hotfix"
        ]
        return random.choice(templates)
    
    def validate_data(self, df):
        """Validate processed data"""
        required_fields = ['id', 'title', 'priority', 'created_date']
        
        for field in required_fields:
            if field not in df.columns:
                return False, f"Missing required field: {field}"
        
        # Check for valid priorities
        valid_priorities = ['P1', 'P2', 'P3']
        invalid_priorities = df[~df['priority'].isin(valid_priorities)]
        if len(invalid_priorities) > 0:
            return False, f"Invalid priority values found: {invalid_priorities['priority'].unique()}"
        
        return True, "Data validation successful"
    
    def get_data_summary(self, df):
        """Get summary statistics of the data"""
        summary = {
            'total_tickets': len(df),
            'date_range': {
                'start': df['created_date'].min(),
                'end': df['created_date'].max()
            },
            'priority_distribution': df['priority'].value_counts().to_dict(),
            'automation_rate': (df['uses_automation'].sum() / len(df) * 100) if len(df) > 0 else 0,
            'avg_resolution_time': df['resolution_time_hours'].mean() if 'resolution_time_hours' in df.columns else 0,
            'total_savings': df['cost_saved_usd'].sum() if 'cost_saved_usd' in df.columns else 0
        }
        return summary
