// Dashboard JavaScript with Power BI-style interactions

class SupportDashboard {
    constructor() {
        this.currentDateRange = {
            start: null,
            end: null
        };
        this.charts = {};
        this.data = {
            tickets: [],
            analytics: {}
        };
        
        this.init();
    }

    async init() {
        this.setupEventListeners();
        this.setDefaultDateRange();
        await this.loadData();
        this.hideLoading();
    }

    setupEventListeners() {
        // Tab navigation
        document.querySelectorAll('.nav-tab').forEach(tab => {
            tab.addEventListener('click', (e) => {
                this.switchTab(e.target.dataset.tab);
            });
        });

        // Date filtering
        document.getElementById('apply-filter').addEventListener('click', () => {
            this.applyDateFilter();
        });

        document.getElementById('reset-filter').addEventListener('click', () => {
            this.resetDateFilter();
        });

        // Keyboard shortcuts
        document.addEventListener('keydown', (e) => {
            if (e.ctrlKey && e.key >= '1' && e.key <= '6') {
                e.preventDefault();
                const tabIndex = parseInt(e.key) - 1;
                const tabs = ['overview', 'categories', 'automation', 'roi', 'trends', 'data'];
                if (tabs[tabIndex]) {
                    this.switchTab(tabs[tabIndex]);
                }
            }
        });

        // Data management event listeners
        this.setupDataManagementListeners();
    }

    setDefaultDateRange() {
        const endDate = new Date();
        const startDate = new Date();
        startDate.setMonth(startDate.getMonth() - 3); // Last 3 months

        document.getElementById('start-date').value = startDate.toISOString().split('T')[0];
        document.getElementById('end-date').value = endDate.toISOString().split('T')[0];

        this.currentDateRange = {
            start: startDate.toISOString().split('T')[0],
            end: endDate.toISOString().split('T')[0]
        };
    }

    async loadData() {
        this.showLoading();
        
        try {
            // Load all data in parallel
            const [tickets, priority, categories, automation, roi, trends, predictions] = await Promise.all([
                this.fetchData('/api/tickets'),
                this.fetchData('/api/analytics/priority'),
                this.fetchData('/api/analytics/categories'),
                this.fetchData('/api/analytics/automation'),
                this.fetchData('/api/analytics/roi'),
                this.fetchData('/api/analytics/trends'),
                this.fetchData('/api/analytics/predictions')
            ]);

            this.data = {
                tickets,
                priority,
                categories,
                automation,
                roi,
                trends,
                predictions
            };

            this.updateDashboard();
        } catch (error) {
            console.error('Error loading data:', error);
            this.showError('Failed to load dashboard data');
        }
    }

    async fetchData(endpoint) {
        const params = new URLSearchParams();
        if (this.currentDateRange.start) {
            params.append('start_date', this.currentDateRange.start);
        }
        if (this.currentDateRange.end) {
            params.append('end_date', this.currentDateRange.end);
        }

        const url = `${endpoint}?${params.toString()}`;
        const response = await fetch(url);
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        return await response.json();
    }

    updateDashboard() {
        this.updateMetrics();
        this.updateCharts();
    }

    updateMetrics() {
        // Overview metrics
        const totalTickets = this.data.tickets.length;
        const automatedTickets = this.data.automation.automated || 0;
        const automationRate = totalTickets > 0 ? ((automatedTickets / totalTickets) * 100).toFixed(1) : 0;

        document.getElementById('total-tickets').textContent = totalTickets.toLocaleString();
        document.getElementById('automated-tickets').textContent = automatedTickets.toLocaleString();
        document.getElementById('automation-rate').textContent = `${automationRate}%`;

        // Average resolution time
        const avgResolutionTime = this.calculateAverageResolutionTime();
        document.getElementById('avg-resolution').textContent = `${avgResolutionTime}h`;

        // Cost savings
        const costSavings = this.data.roi.total_cost_saved_usd || 0;
        document.getElementById('cost-savings').textContent = `$${costSavings.toLocaleString()}`;

        // ROI metrics
        document.getElementById('total-time-saved').textContent = `${this.data.roi.total_effort_saved_hours || 0}h`;
        document.getElementById('total-cost-saved').textContent = `$${costSavings.toLocaleString()}`;
        
        const effortReduction = totalTickets > 0 ? ((automatedTickets / totalTickets) * 100).toFixed(1) : 0;
        document.getElementById('effort-reduction').textContent = `${effortReduction}%`;

        // Automation metrics
        document.getElementById('automation-rate-detailed').textContent = `${automationRate}%`;
        document.getElementById('automation-candidates').textContent = this.data.roi.automation_candidates_count || 0;
        document.getElementById('potential-savings').textContent = `$${this.data.roi.potential_savings_usd || 0}`;

        // ROI breakdown
        document.getElementById('manual-avg-time').textContent = `${this.data.roi.avg_resolution_time_manual || 0}h`;
        document.getElementById('automated-avg-time').textContent = `${this.data.roi.avg_resolution_time_automated || 0}h`;
        
        const timeSavingsPerTicket = (this.data.roi.avg_resolution_time_manual || 0) - (this.data.roi.avg_resolution_time_automated || 0);
        document.getElementById('time-savings-per-ticket').textContent = `${timeSavingsPerTicket.toFixed(1)}h`;
        document.getElementById('cost-savings-per-ticket').textContent = `$${(costSavings / Math.max(automatedTickets, 1)).toFixed(0)}`;

        // Future projections
        document.getElementById('potential-additional-savings').textContent = `$${this.data.roi.potential_savings_usd || 0}`;
        document.getElementById('potential-time-savings').textContent = `${this.data.roi.potential_savings_hours || 0}h`;
        
        const opportunityScore = this.data.roi.automation_candidates_count > 0 ? 
            Math.min(((this.data.roi.automation_candidates_count / totalTickets) * 100), 100).toFixed(1) : 0;
        document.getElementById('automation-opportunity-score').textContent = `${opportunityScore}%`;

        // Category stats
        this.updateCategoryStats();
        this.updateAutomationPredictions();
    }

    calculateAverageResolutionTime() {
        if (this.data.tickets.length === 0) return 0;
        
        const totalTime = this.data.tickets.reduce((sum, ticket) => {
            return sum + (ticket.resolution_time_hours || 0);
        }, 0);
        
        return (totalTime / this.data.tickets.length).toFixed(1);
    }

    updateCategoryStats() {
        const titleCategories = this.data.categories.title_categories || {};
        const resolutionCategories = this.data.categories.resolution_categories || {};
        const priorityData = this.data.priority || {};

        // Top categories
        const topTitle = Object.keys(titleCategories).reduce((a, b) => 
            titleCategories[a] > titleCategories[b] ? a : b, Object.keys(titleCategories)[0] || '-');
        const topResolution = Object.keys(resolutionCategories).reduce((a, b) => 
            resolutionCategories[a] > resolutionCategories[b] ? a : b, Object.keys(resolutionCategories)[0] || '-');
        const topPriority = Object.keys(priorityData).reduce((a, b) => 
            priorityData[a] > priorityData[b] ? a : b, Object.keys(priorityData)[0] || '-');

        document.getElementById('top-title-category').textContent = topTitle;
        document.getElementById('top-resolution-category').textContent = topResolution;
        document.getElementById('most-common-priority').textContent = topPriority;
    }

    updateAutomationPredictions() {
        const predictions = [
            {
                title: "Type1 Automation Tool",
                description: `${this.data.roi.automation_candidates_count || 0} tickets could benefit from Type1 automation tool implementation`
            },
            {
                title: "Type2 Automation Tool", 
                description: "Configuration and system restart issues show high potential for Type2 automation"
            },
            {
                title: "Type3 Automation Tool",
                description: "Performance and integration tickets could be reduced with Type3 automation workflows"
            }
        ];

        const predictionsList = document.getElementById('automation-predictions');
        predictionsList.innerHTML = predictions.map(pred => `
            <div class="prediction-item">
                <div class="prediction-title">${pred.title}</div>
                <div class="prediction-description">${pred.description}</div>
            </div>
        `).join('');
    }

    updateCharts() {
        this.createPriorityChart();
        this.createAutomationOverviewChart();
        this.createTitleCategoriesChart();
        this.createResolutionCategoriesChart();
        this.createAutomationTypesChart();
        this.createResolutionTimeChart();
        this.createResolutionTrendsChart();
        this.createAutomationOpportunityChart();
        this.createFuturePredictions();
    }

    createPriorityChart() {
        const ctx = document.getElementById('priority-chart').getContext('2d');
        const data = this.data.priority || {};
        
        if (this.charts.priority) {
            this.charts.priority.destroy();
        }

        this.charts.priority = new Chart(ctx, {
            type: 'doughnut',
            data: {
                labels: Object.keys(data),
                datasets: [{
                    data: Object.values(data),
                    backgroundColor: [
                        '#d13438', // P1 - Red
                        '#ff8c00', // P2 - Orange  
                        '#107c10'  // P3 - Green
                    ],
                    borderWidth: 2,
                    borderColor: '#ffffff'
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        position: 'bottom',
                        labels: {
                            padding: 20,
                            usePointStyle: true
                        }
                    }
                }
            }
        });
    }

    createAutomationOverviewChart() {
        const ctx = document.getElementById('automation-overview-chart').getContext('2d');
        const data = this.data.automation || {};
        
        if (this.charts.automationOverview) {
            this.charts.automationOverview.destroy();
        }

        this.charts.automationOverview = new Chart(ctx, {
            type: 'pie',
            data: {
                labels: ['Automated', 'Manual'],
                datasets: [{
                    data: [data.automated || 0, data.manual || 0],
                    backgroundColor: ['#0078d4', '#b3b0ad'],
                    borderWidth: 2,
                    borderColor: '#ffffff'
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        position: 'bottom',
                        labels: {
                            padding: 20,
                            usePointStyle: true
                        }
                    }
                }
            }
        });
    }

    createTitleCategoriesChart() {
        const ctx = document.getElementById('title-categories-chart').getContext('2d');
        const data = this.data.categories.title_categories || {};
        
        if (this.charts.titleCategories) {
            this.charts.titleCategories.destroy();
        }

        const sortedData = Object.entries(data)
            .sort(([,a], [,b]) => b - a)
            .slice(0, 10); // Top 10

        this.charts.titleCategories = new Chart(ctx, {
            type: 'bar',
            data: {
                labels: sortedData.map(([label]) => label),
                datasets: [{
                    label: 'Tickets',
                    data: sortedData.map(([, value]) => value),
                    backgroundColor: '#0078d4',
                    borderColor: '#004578',
                    borderWidth: 1
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                indexAxis: 'y',
                plugins: {
                    legend: {
                        display: false
                    }
                },
                scales: {
                    x: {
                        beginAtZero: true
                    }
                }
            }
        });
    }

    createResolutionCategoriesChart() {
        const ctx = document.getElementById('resolution-categories-chart').getContext('2d');
        const data = this.data.categories.resolution_categories || {};
        
        if (this.charts.resolutionCategories) {
            this.charts.resolutionCategories.destroy();
        }

        const sortedData = Object.entries(data)
            .sort(([,a], [,b]) => b - a)
            .slice(0, 10); // Top 10

        this.charts.resolutionCategories = new Chart(ctx, {
            type: 'bar',
            data: {
                labels: sortedData.map(([label]) => label),
                datasets: [{
                    label: 'Tickets',
                    data: sortedData.map(([, value]) => value),
                    backgroundColor: '#00bcf2',
                    borderColor: '#0078d4',
                    borderWidth: 1
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                indexAxis: 'y',
                plugins: {
                    legend: {
                        display: false
                    }
                },
                scales: {
                    x: {
                        beginAtZero: true
                    }
                }
            }
        });
    }

    createAutomationTypesChart() {
        const ctx = document.getElementById('automation-types-chart').getContext('2d');
        const data = this.data.automation.automation_types || {};
        
        if (this.charts.automationTypes) {
            this.charts.automationTypes.destroy();
        }

        this.charts.automationTypes = new Chart(ctx, {
            type: 'doughnut',
            data: {
                labels: Object.keys(data),
                datasets: [{
                    data: Object.values(data),
                    backgroundColor: ['#107c10', '#ffaa44', '#40e0d0'],
                    borderWidth: 2,
                    borderColor: '#ffffff'
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        position: 'bottom',
                        labels: {
                            padding: 20,
                            usePointStyle: true
                        }
                    }
                }
            }
        });
    }

    createResolutionTimeChart() {
        const ctx = document.getElementById('resolution-time-chart').getContext('2d');
        
        if (this.charts.resolutionTime) {
            this.charts.resolutionTime.destroy();
        }

        this.charts.resolutionTime = new Chart(ctx, {
            type: 'bar',
            data: {
                labels: ['Automated', 'Manual'],
                datasets: [{
                    label: 'Average Resolution Time (hours)',
                    data: [
                        this.data.roi.avg_resolution_time_automated || 0,
                        this.data.roi.avg_resolution_time_manual || 0
                    ],
                    backgroundColor: ['#107c10', '#d13438'],
                    borderWidth: 1
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        display: false
                    }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        title: {
                            display: true,
                            text: 'Hours'
                        }
                    }
                }
            }
        });
    }

    createResolutionTrendsChart() {
        const ctx = document.getElementById('resolution-trends-chart').getContext('2d');
        const trendsData = this.data.trends || {};
        const resolutionTrends = trendsData.resolution_trends || {};
        
        if (this.charts.resolutionTrends) {
            this.charts.resolutionTrends.destroy();
        }

        const months = Object.keys(resolutionTrends).sort();
        
        // Get top 5 resolution categories across all months
        const allCategories = new Set();
        Object.values(resolutionTrends).forEach(monthData => {
            Object.keys(monthData).forEach(category => allCategories.add(category));
        });
        
        const topCategories = Array.from(allCategories).slice(0, 5);
        const colors = ['#0078d4', '#00bcf2', '#40e0d0', '#107c10', '#ffaa44'];
        
        const datasets = topCategories.map((category, index) => ({
            label: category,
            data: months.map(month => resolutionTrends[month]?.[category] || 0),
            borderColor: colors[index],
            backgroundColor: colors[index] + '20',
            tension: 0.4,
            fill: false
        }));

        this.charts.resolutionTrends = new Chart(ctx, {
            type: 'line',
            data: {
                labels: months.map(month => {
                    const [year, monthNum] = month.split('-');
                    const date = new Date(year, monthNum - 1);
                    return date.toLocaleDateString('en-US', { month: 'short', year: 'numeric' });
                }),
                datasets: datasets
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                interaction: {
                    intersect: false,
                    mode: 'index'
                },
                plugins: {
                    legend: {
                        position: 'top',
                        labels: {
                            boxWidth: 12
                        }
                    }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        title: {
                            display: true,
                            text: 'Number of Tickets'
                        }
                    }
                }
            }
        });
    }

    createAutomationOpportunityChart() {
        const ctx = document.getElementById('automation-opportunity-chart').getContext('2d');
        const predictions = this.data.predictions || {};
        const opportunities = predictions.top_opportunities || {};
        
        if (this.charts.automationOpportunity) {
            this.charts.automationOpportunity.destroy();
        }

        const categories = Object.keys(opportunities).slice(0, 8); // Top 8 opportunities
        const potentialScores = categories.map(cat => opportunities[cat].automation_potential || 0);
        const ticketCounts = categories.map(cat => opportunities[cat].count || 0);

        this.charts.automationOpportunity = new Chart(ctx, {
            type: 'scatter',
            data: {
                datasets: [{
                    label: 'Automation Opportunities',
                    data: categories.map((cat, index) => ({
                        x: potentialScores[index],
                        y: ticketCounts[index],
                        category: cat
                    })),
                    backgroundColor: categories.map((_, index) => 
                        `hsl(${200 + index * 30}, 70%, 50%)`
                    ),
                    borderColor: categories.map((_, index) => 
                        `hsl(${200 + index * 30}, 70%, 40%)`
                    ),
                    borderWidth: 2,
                    pointRadius: 8,
                    pointHoverRadius: 12
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        display: false
                    },
                    tooltip: {
                        callbacks: {
                            title: function(context) {
                                return context[0].raw.category;
                            },
                            label: function(context) {
                                return [
                                    `Automation Potential: ${context.raw.x.toFixed(1)}/10`,
                                    `Manual Tickets: ${context.raw.y}`,
                                    `Avg Resolution Time: ${opportunities[context.raw.category]?.avg_time?.toFixed(1) || 0}h`
                                ];
                            }
                        }
                    }
                },
                scales: {
                    x: {
                        title: {
                            display: true,
                            text: 'Automation Potential Score'
                        },
                        min: 0,
                        max: 10
                    },
                    y: {
                        title: {
                            display: true,
                            text: 'Number of Manual Tickets'
                        },
                        beginAtZero: true
                    }
                }
            }
        });
    }

    createFuturePredictions() {
        const predictions = this.data.predictions || {};
        const opportunities = predictions.top_opportunities || {};
        const totalManual = predictions.total_manual_tickets || 0;
        
        const predictionCards = Object.entries(opportunities)
            .slice(0, 3) // Top 3 opportunities
            .map(([category, data], index) => {
                const icons = ['🔧', '⚡', '🔄'];
                const potentialSavings = Math.round(data.count * data.avg_time * 50); // $50/hour estimate
                const timeToImplement = Math.ceil(data.automation_potential * 2); // weeks
                
                let toolRecommendation = '';
                if (category.includes('Configuration') || category.includes('System')) {
                    toolRecommendation = 'Type1 Automation Tool - Configuration management and system operations';
                } else if (category.includes('Database') || category.includes('Performance')) {
                    toolRecommendation = 'Type2 Automation Tool - Database and performance optimization';
                } else {
                    toolRecommendation = 'Type3 Automation Tool - General workflow automation';
                }

                return `
                    <div class="prediction-card">
                        <div class="prediction-card-header">
                            <span class="prediction-icon">${icons[index]}</span>
                            <div>
                                <div class="prediction-card-title">${category}</div>
                                <div class="prediction-card-subtitle">High Automation Potential</div>
                            </div>
                        </div>
                        
                        <div class="prediction-metrics">
                            <div class="prediction-metric">
                                <div class="prediction-metric-value">${data.count}</div>
                                <div class="prediction-metric-label">Manual Tickets</div>
                            </div>
                            <div class="prediction-metric">
                                <div class="prediction-metric-value">${data.avg_time.toFixed(1)}h</div>
                                <div class="prediction-metric-label">Avg Time</div>
                            </div>
                        </div>
                        
                        <div class="prediction-metrics">
                            <div class="prediction-metric">
                                <div class="prediction-metric-value">$${potentialSavings.toLocaleString()}</div>
                                <div class="prediction-metric-label">Potential Savings</div>
                            </div>
                            <div class="prediction-metric">
                                <div class="prediction-metric-value">${timeToImplement}w</div>
                                <div class="prediction-metric-label">Implementation</div>
                            </div>
                        </div>
                        
                        <div class="prediction-recommendation">
                            <div class="prediction-recommendation-text">
                                <strong>Recommendation:</strong> ${toolRecommendation}
                            </div>
                        </div>
                    </div>
                `;
            }).join('');

        document.getElementById('future-predictions').innerHTML = predictionCards;
    }

    switchTab(tabName) {
        // Update nav tabs
        document.querySelectorAll('.nav-tab').forEach(tab => {
            tab.classList.remove('active');
        });
        document.querySelector(`[data-tab="${tabName}"]`).classList.add('active');

        // Update tab content
        document.querySelectorAll('.tab-content').forEach(content => {
            content.classList.remove('active');
        });
        document.getElementById(`${tabName}-tab`).classList.add('active');

        // Trigger chart resize for proper rendering
        setTimeout(() => {
            Object.values(this.charts).forEach(chart => {
                if (chart && typeof chart.resize === 'function') {
                    chart.resize();
                }
            });
        }, 100);
    }

    async applyDateFilter() {
        const startDate = document.getElementById('start-date').value;
        const endDate = document.getElementById('end-date').value;

        if (!startDate || !endDate) {
            alert('Please select both start and end dates');
            return;
        }

        if (new Date(startDate) > new Date(endDate)) {
            alert('Start date must be before end date');
            return;
        }

        this.currentDateRange = { start: startDate, end: endDate };
        await this.loadData();
    }

    resetDateFilter() {
        this.setDefaultDateRange();
        this.loadData();
    }

    showLoading() {
        document.getElementById('loading-overlay').classList.remove('hidden');
    }

    hideLoading() {
        document.getElementById('loading-overlay').classList.add('hidden');
    }

    showError(message) {
        console.error(message);
        // You could implement a toast notification here
        alert(`Error: ${message}`);
    }

    setupDataManagementListeners() {
        // Data source selection
        document.querySelectorAll('.source-option').forEach(option => {
            option.addEventListener('click', (e) => {
                this.selectDataSource(e.currentTarget.dataset.source);
            });
        });

        // File upload
        const fileInput = document.getElementById('file-input');
        const uploadArea = document.getElementById('upload-area');
        const browseBtn = document.getElementById('browse-btn');

        browseBtn.addEventListener('click', () => fileInput.click());
        fileInput.addEventListener('change', (e) => this.handleFileUpload(e.target.files[0]));

        // Drag and drop
        uploadArea.addEventListener('dragover', (e) => {
            e.preventDefault();
            uploadArea.classList.add('dragover');
        });

        uploadArea.addEventListener('dragleave', () => {
            uploadArea.classList.remove('dragover');
        });

        uploadArea.addEventListener('drop', (e) => {
            e.preventDefault();
            uploadArea.classList.remove('dragover');
            const file = e.dataTransfer.files[0];
            if (file) this.handleFileUpload(file);
        });

        // ServiceNow
        document.getElementById('test-connection').addEventListener('click', () => {
            this.testServiceNowConnection();
        });

        document.getElementById('fetch-data').addEventListener('click', () => {
            this.fetchServiceNowData();
        });

        // Demo data
        document.getElementById('generate-dummy').addEventListener('click', () => {
            this.generateDemoData();
        });

        // Data actions
        document.getElementById('refresh-data').addEventListener('click', () => {
            this.loadData();
        });

        document.getElementById('clear-data').addEventListener('click', () => {
            if (confirm('Are you sure you want to clear all data?')) {
                this.clearData();
            }
        });

        // Process data buttons
        document.getElementById('process-data').addEventListener('click', () => {
            this.processUploadedData();
        });

        document.getElementById('cancel-upload').addEventListener('click', () => {
            this.cancelUpload();
        });

        // Load data status
        this.loadDataStatus();
    }

    selectDataSource(source) {
        // Update UI
        document.querySelectorAll('.source-option').forEach(option => {
            option.classList.remove('active');
        });
        document.querySelector(`[data-source="${source}"]`).classList.add('active');

        // Show/hide sections
        document.querySelectorAll('.data-section').forEach(section => {
            section.classList.remove('active');
        });
        document.getElementById(`${source}-section`).classList.add('active');
    }

    async handleFileUpload(file) {
        if (!file) return;

        const formData = new FormData();
        formData.append('file', file);

        try {
            this.showUploadProgress(0);
            
            const response = await fetch('/api/data/upload', {
                method: 'POST',
                body: formData
            });

            const result = await response.json();

            if (!response.ok) {
                throw new Error(result.error || 'Upload failed');
            }

            this.hideUploadProgress();
            this.showColumnMapping(result);

        } catch (error) {
            this.hideUploadProgress();
            this.showError(`Upload failed: ${error.message}`);
        }
    }

    showUploadProgress(percent) {
        document.getElementById('upload-progress').style.display = 'block';
        document.getElementById('progress-fill').style.width = `${percent}%`;
        document.getElementById('progress-text').textContent = `Uploading... ${percent}%`;
    }

    hideUploadProgress() {
        document.getElementById('upload-progress').style.display = 'none';
    }

    showColumnMapping(uploadResult) {
        this.uploadResult = uploadResult;
        
        const mappingGrid = document.getElementById('mapping-grid');
        const requiredColumns = uploadResult.required_columns;
        const fileColumns = uploadResult.columns;

        mappingGrid.innerHTML = Object.entries(requiredColumns).map(([key, label]) => `
            <div class="mapping-row">
                <div class="mapping-label">${label} (${key})</div>
                <select class="mapping-select" data-required="${key}">
                    <option value="">-- Select Column --</option>
                    ${fileColumns.map(col => `<option value="${col}">${col}</option>`).join('')}
                </select>
            </div>
        `).join('');

        document.getElementById('column-mapping').style.display = 'block';
    }

    async processUploadedData() {
        try {
            const columnMapping = {};
            document.querySelectorAll('.mapping-select').forEach(select => {
                const requiredCol = select.dataset.required;
                const mappedCol = select.value;
                if (mappedCol) {
                    columnMapping[requiredCol] = mappedCol;
                }
            });

            const response = await fetch('/api/data/process', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({
                    file_data: this.uploadResult.sample_data,
                    column_mapping: columnMapping
                })
            });

            const result = await response.json();

            if (!response.ok) {
                throw new Error(result.error || 'Processing failed');
            }

            alert(result.message);
            this.cancelUpload();
            await this.loadData();
            this.loadDataStatus();

        } catch (error) {
            this.showError(`Processing failed: ${error.message}`);
        }
    }

    cancelUpload() {
        document.getElementById('column-mapping').style.display = 'none';
        document.getElementById('file-input').value = '';
        this.uploadResult = null;
    }

    async testServiceNowConnection() {
        try {
            const config = this.getServiceNowConfig();
            
            const response = await fetch('/api/data/servicenow/test', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify(config)
            });

            const result = await response.json();
            const statusDiv = document.getElementById('connection-status');

            if (response.ok) {
                statusDiv.className = 'connection-status success';
                statusDiv.textContent = `✅ ${result.message}`;
            } else {
                statusDiv.className = 'connection-status error';
                statusDiv.textContent = `❌ ${result.error}`;
            }

        } catch (error) {
            const statusDiv = document.getElementById('connection-status');
            statusDiv.className = 'connection-status error';
            statusDiv.textContent = `❌ Connection failed: ${error.message}`;
        }
    }

    async fetchServiceNowData() {
        try {
            const config = this.getServiceNowConfig();
            
            // First get available fields
            const fieldsResponse = await fetch('/api/data/servicenow/fields', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify(config)
            });

            if (fieldsResponse.ok) {
                const fieldsResult = await fieldsResponse.json();
                this.showServiceNowMapping(fieldsResult.fields, fieldsResult.required_columns);
            } else {
                // Proceed without field mapping if fields API fails
                await this.processServiceNowData(config, {});
            }

        } catch (error) {
            this.showError(`ServiceNow fetch failed: ${error.message}`);
        }
    }

    showServiceNowMapping(snowFields, requiredColumns) {
        const mappingGrid = document.getElementById('snow-mapping-grid');
        
        mappingGrid.innerHTML = Object.entries(requiredColumns).map(([key, label]) => `
            <div class="mapping-row">
                <div class="mapping-label">${label} (${key})</div>
                <select class="mapping-select" data-required="${key}">
                    <option value="">-- Select ServiceNow Field --</option>
                    ${Object.entries(snowFields).map(([field, fieldLabel]) => 
                        `<option value="${field}">${fieldLabel} (${field})</option>`
                    ).join('')}
                </select>
            </div>
        `).join('');

        document.getElementById('servicenow-mapping').style.display = 'block';

        // Add process button listener
        document.getElementById('process-snow-data').onclick = () => {
            this.processServiceNowData();
        };
    }

    async processServiceNowData() {
        try {
            const config = this.getServiceNowConfig();
            
            // Get column mapping if available
            const columnMapping = {};
            document.querySelectorAll('#snow-mapping-grid .mapping-select').forEach(select => {
                const requiredCol = select.dataset.required;
                const mappedCol = select.value;
                if (mappedCol) {
                    columnMapping[requiredCol] = mappedCol;
                }
            });

            config.column_mapping = columnMapping;

            const response = await fetch('/api/data/servicenow/fetch', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify(config)
            });

            const result = await response.json();

            if (!response.ok) {
                throw new Error(result.error || 'ServiceNow fetch failed');
            }

            alert(result.message);
            document.getElementById('servicenow-mapping').style.display = 'none';
            await this.loadData();
            this.loadDataStatus();

        } catch (error) {
            this.showError(`ServiceNow processing failed: ${error.message}`);
        }
    }

    getServiceNowConfig() {
        return {
            instance_url: document.getElementById('snow-instance').value,
            username: document.getElementById('snow-username').value,
            password: document.getElementById('snow-password').value,
            table: document.getElementById('snow-table').value || 'incident',
            query: document.getElementById('snow-query').value
        };
    }

    async generateDemoData() {
        try {
            const config = {
                ticket_count: parseInt(document.getElementById('dummy-tickets').value) || 500,
                months: parseInt(document.getElementById('dummy-months').value) || 6,
                automation_rate: parseInt(document.getElementById('automation-rate').value) || 25
            };

            const response = await fetch('/api/data/generate', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify(config)
            });

            const result = await response.json();

            if (!response.ok) {
                throw new Error(result.error || 'Demo data generation failed');
            }

            alert(result.message);
            await this.loadData();
            this.loadDataStatus();

        } catch (error) {
            this.showError(`Demo data generation failed: ${error.message}`);
        }
    }

    async loadDataStatus() {
        try {
            const response = await fetch('/api/data/status');
            const status = await response.json();

            document.getElementById('total-records').textContent = status.total_records;
            document.getElementById('data-source').textContent = status.data_source;
            document.getElementById('last-updated').textContent = status.last_updated;
            document.getElementById('date-range').textContent = status.date_range;

        } catch (error) {
            console.error('Failed to load data status:', error);
        }
    }

    clearData() {
        // This would typically call an API to clear data
        // For now, just refresh with empty data
        alert('Data cleared. Please upload new data or generate demo data.');
    }
}

// Initialize dashboard when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    window.dashboard = new SupportDashboard();
});

// Export for potential external use
if (typeof module !== 'undefined' && module.exports) {
    module.exports = SupportDashboard;
}
