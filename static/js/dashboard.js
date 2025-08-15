// Dashboard JavaScript
class CampaignDashboard {
    constructor() {
        this.charts = {};
        this.currentData = null;
        this.filters = {
            platform: 'all',
            campaignType: 'all',
            status: 'all',
            startDate: null,
            endDate: null
        };
        
        this.init();
    }
    
    init() {
        this.setupEventListeners();
        this.setupDateRange();
        this.loadInitialData();
        this.hideLoadingOverlay();
    }
    
    setupEventListeners() {
        // Sidebar toggle
        const sidebarToggle = document.getElementById('sidebarToggle');
        const sidebar = document.querySelector('.sidebar');
        
        sidebarToggle?.addEventListener('click', () => {
            sidebar.classList.toggle('open');
        });
        
        // Filter changes
        document.getElementById('platformFilter')?.addEventListener('change', (e) => {
            this.filters.platform = e.target.value;
            this.loadCampaignData();
        });
        
        document.getElementById('campaignTypeFilter')?.addEventListener('change', (e) => {
            this.filters.campaignType = e.target.value;
            this.loadCampaignData();
        });
        
        document.getElementById('statusFilter')?.addEventListener('change', (e) => {
            this.filters.status = e.target.value;
            this.loadCampaignData();
        });
        
        // Date range
        document.getElementById('applyDateRange')?.addEventListener('click', () => {
            this.filters.startDate = document.getElementById('startDate').value;
            this.filters.endDate = document.getElementById('endDate').value;
            this.loadCampaignData();
        });
        
        // Refresh data
        document.getElementById('refreshData')?.addEventListener('click', () => {
            this.loadCampaignData();
        });
        
        // Chart controls
        document.querySelectorAll('.chart-btn').forEach(btn => {
            btn.addEventListener('click', (e) => {
                document.querySelectorAll('.chart-btn').forEach(b => b.classList.remove('active'));
                e.target.classList.add('active');
                this.updatePerformanceChart(e.target.dataset.metric);
            });
        });
        
        // Export PDF
        document.getElementById('exportPdfBtn')?.addEventListener('click', () => {
            this.exportPDF();
        });
        
        // Optimize all campaigns
        document.getElementById('optimizeAllBtn')?.addEventListener('click', () => {
            this.optimizeAllCampaigns();
        });
        
        // Modal close
        document.getElementById('closeRecommendationsModal')?.addEventListener('click', () => {
            this.closeModal('recommendationsModal');
        });
        
        // Close modal when clicking outside
        document.getElementById('recommendationsModal')?.addEventListener('click', (e) => {
            if (e.target.id === 'recommendationsModal') {
                this.closeModal('recommendationsModal');
            }
        });
    }
    
    setupDateRange() {
        const endDate = new Date();
        const startDate = new Date();
        startDate.setDate(startDate.getDate() - 30);
        
        document.getElementById('startDate').value = startDate.toISOString().split('T')[0];
        document.getElementById('endDate').value = endDate.toISOString().split('T')[0];
        
        this.filters.startDate = startDate.toISOString().split('T')[0];
        this.filters.endDate = endDate.toISOString().split('T')[0];
    }
    
    async loadInitialData() {
        await this.loadCampaignData();
        this.initializeCharts();
    }
    
    async loadCampaignData() {
        try {
            this.showLoadingOverlay();
            
            // Build query parameters
            const params = new URLSearchParams();
            Object.keys(this.filters).forEach(key => {
                if (this.filters[key] && this.filters[key] !== 'all') {
                    params.append(key === 'campaignType' ? 'campaign_type' : 
                                key === 'startDate' ? 'start_date' :
                                key === 'endDate' ? 'end_date' : key, this.filters[key]);
                }
            });
            
            // Load campaigns
            const campaignsResponse = await fetch(`/api/campaigns?${params}`);
            const campaignsData = await campaignsResponse.json();
            
            // Load metrics
            const metricsResponse = await fetch(`/api/metrics?${params}`);
            const metricsData = await metricsResponse.json();
            
            if (campaignsData.success && metricsData.success) {
                this.currentData = {
                    campaigns: campaignsData.data,
                    metrics: metricsData.data
                };
                
                this.updateMetricsCards();
                this.updateCampaignsTable();
                this.updateCharts();
            } else {
                this.showToast('Error loading campaign data', 'error');
            }
            
        } catch (error) {
            console.error('Error loading campaign data:', error);
            this.showToast('Error loading campaign data', 'error');
        } finally {
            this.hideLoadingOverlay();
        }
    }
    
    updateMetricsCards() {
        if (!this.currentData?.metrics) return;
        
        const metrics = this.currentData.metrics;
        
        // Update metric values
        document.getElementById('totalSpend').textContent = this.formatCurrency(metrics.total_spend);
        document.getElementById('totalImpressions').textContent = this.formatNumber(metrics.total_impressions);
        document.getElementById('totalClicks').textContent = this.formatNumber(metrics.total_clicks);
        document.getElementById('totalConversions').textContent = this.formatNumber(metrics.total_conversions);
        document.getElementById('avgCTR').textContent = metrics.avg_ctr.toFixed(2) + '%';
        document.getElementById('avgCPC').textContent = this.formatCurrency(metrics.avg_cpc);
        
        // Update change indicators (mock data for now)
        this.updateChangeIndicator('spendChange', 12.5);
        this.updateChangeIndicator('impressionsChange', 8.3);
        this.updateChangeIndicator('clicksChange', 15.2);
        this.updateChangeIndicator('conversionsChange', 22.1);
        this.updateChangeIndicator('ctrChange', 5.7);
        this.updateChangeIndicator('cpcChange', -3.4);
    }
    
    updateChangeIndicator(elementId, change) {
        const element = document.getElementById(elementId);
        if (!element) return;
        
        element.textContent = (change > 0 ? '+' : '') + change.toFixed(1) + '%';
        element.className = `metric-change ${change >= 0 ? 'positive' : 'negative'}`;
    }
    
    updateCampaignsTable() {
        if (!this.currentData?.campaigns) return;
        
        const tbody = document.getElementById('campaignsTableBody');
        tbody.innerHTML = '';
        
        this.currentData.campaigns.forEach(campaign => {
            const row = document.createElement('tr');
            row.innerHTML = `
                <td>
                    <div class="campaign-name" title="${campaign.name}">
                        ${campaign.name.length > 30 ? campaign.name.substring(0, 30) + '...' : campaign.name}
                    </div>
                </td>
                <td>
                    <span class="platform-badge platform-${campaign.platform}">
                        ${campaign.platform.charAt(0).toUpperCase() + campaign.platform.slice(1)}
                    </span>
                </td>
                <td>${campaign.type || 'Unknown'}</td>
                <td>
                    <span class="status-badge status-${campaign.status.toLowerCase()}">
                        ${campaign.status}
                    </span>
                </td>
                <td>${this.formatNumber(campaign.impressions)}</td>
                <td>${this.formatNumber(campaign.clicks)}</td>
                <td>${this.formatCurrency(campaign.spend)}</td>
                <td>${this.formatNumber(campaign.conversions)}</td>
                <td>${campaign.ctr.toFixed(2)}%</td>
                <td>${this.formatCurrency(campaign.cpc)}</td>
                <td>${this.formatCurrency(campaign.cpa)}</td>
                <td>
                    <button class="btn btn-primary btn-sm" onclick="dashboard.optimizeCampaign('${campaign.id}', '${campaign.platform}')">
                        <i class="fas fa-magic"></i> Optimize
                    </button>
                </td>
            `;
            tbody.appendChild(row);
        });
    }
    
    initializeCharts() {
        this.initPerformanceChart();
        this.initPlatformChart();
    }
    
    initPerformanceChart() {
        const ctx = document.getElementById('performanceChart');
        if (!ctx) return;
        
        // Mock time series data
        const labels = this.generateDateLabels(30);
        const spendData = this.generateMockTimeSeriesData(30, 100, 500);
        const clicksData = this.generateMockTimeSeriesData(30, 50, 200);
        const conversionsData = this.generateMockTimeSeriesData(30, 5, 25);
        
        this.charts.performance = new Chart(ctx, {
            type: 'line',
            data: {
                labels: labels,
                datasets: [{
                    label: 'Spend ($)',
                    data: spendData,
                    borderColor: '#00d4ff',
                    backgroundColor: 'rgba(0, 212, 255, 0.1)',
                    tension: 0.4,
                    fill: true
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        labels: {
                            color: '#b8c5d6'
                        }
                    }
                },
                scales: {
                    x: {
                        ticks: {
                            color: '#8892a6'
                        },
                        grid: {
                            color: '#374151'
                        }
                    },
                    y: {
                        ticks: {
                            color: '#8892a6'
                        },
                        grid: {
                            color: '#374151'
                        }
                    }
                }
            }
        });
        
        // Store data for switching
        this.chartData = {
            spend: spendData,
            clicks: clicksData,
            conversions: conversionsData
        };
    }
    
    initPlatformChart() {
        const ctx = document.getElementById('platformChart');
        if (!ctx) return;
        
        const platformData = this.currentData?.metrics?.platform_breakdown || {};
        const labels = Object.keys(platformData).map(p => p.charAt(0).toUpperCase() + p.slice(1));
        const spendData = Object.values(platformData).map(p => p.spend || 0);
        
        // If no real data, use mock data
        if (labels.length === 0) {
            labels.push('Google', 'Meta');
            spendData.push(3567.89, 2876.43);
        }
        
        this.charts.platform = new Chart(ctx, {
            type: 'doughnut',
            data: {
                labels: labels,
                datasets: [{
                    data: spendData,
                    backgroundColor: [
                        '#667eea',
                        '#764ba2',
                        '#f093fb',
                        '#f5576c'
                    ],
                    borderWidth: 0
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        position: 'bottom',
                        labels: {
                            color: '#b8c5d6',
                            padding: 20
                        }
                    }
                }
            }
        });
    }
    
    updateCharts() {
        this.updatePlatformChart();
    }
    
    updatePlatformChart() {
        if (!this.charts.platform || !this.currentData?.metrics?.platform_breakdown) return;
        
        const platformData = this.currentData.metrics.platform_breakdown;
        const labels = Object.keys(platformData).map(p => p.charAt(0).toUpperCase() + p.slice(1));
        const spendData = Object.values(platformData).map(p => p.spend || 0);
        
        this.charts.platform.data.labels = labels;
        this.charts.platform.data.datasets[0].data = spendData;
        this.charts.platform.update();
    }
    
    updatePerformanceChart(metric) {
        if (!this.charts.performance || !this.chartData) return;
        
        const dataset = this.charts.performance.data.datasets[0];
        dataset.data = this.chartData[metric];
        dataset.label = metric.charAt(0).toUpperCase() + metric.slice(1) + 
                       (metric === 'spend' ? ' ($)' : '');
        
        // Update colors based on metric
        const colors = {
            spend: '#00d4ff',
            clicks: '#10b981',
            conversions: '#f59e0b'
        };
        
        dataset.borderColor = colors[metric];
        dataset.backgroundColor = colors[metric] + '20';
        
        this.charts.performance.update();
    }
    
    async optimizeCampaign(campaignId, platform) {
        try {
            this.showLoadingOverlay();
            
            const response = await fetch('/api/optimize', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    campaign_id: campaignId,
                    platform: platform
                })
            });
            
            const data = await response.json();
            
            if (data.success) {
                this.showRecommendations(data.data);
            } else {
                this.showToast('Error generating recommendations', 'error');
            }
            
        } catch (error) {
            console.error('Error optimizing campaign:', error);
            this.showToast('Error generating recommendations', 'error');
        } finally {
            this.hideLoadingOverlay();
        }
    }
    
    async optimizeAllCampaigns() {
        if (!this.currentData?.campaigns) return;
        
        this.showToast('Generating recommendations for all campaigns...', 'info');
        
        // For demo purposes, show recommendations for the first campaign
        const firstCampaign = this.currentData.campaigns[0];
        if (firstCampaign) {
            await this.optimizeCampaign(firstCampaign.id, firstCampaign.platform);
        }
    }
    
    showRecommendations(recommendations) {
        const modal = document.getElementById('recommendationsModal');
        const content = document.getElementById('recommendationsContent');
        
        let html = `
            <div class="recommendation-summary">
                <h4>Campaign: ${recommendations.campaign_name}</h4>
                <p>Priority Score: <span class="priority-badge priority-${this.getPriorityClass(recommendations.priority_score)}">${recommendations.priority_score}/100</span></p>
                <p class="recommendation-summary-text">${recommendations.summary}</p>
            </div>
        `;
        
        recommendations.recommendations.forEach(rec => {
            html += `
                <div class="recommendation-item">
                    <div class="recommendation-header">
                        <h5 class="recommendation-category">${rec.category}</h5>
                        <span class="priority-badge priority-${rec.impact}">${rec.impact.toUpperCase()}</span>
                    </div>
                    <ul class="recommendation-actions">
                        ${rec.actions.map(action => `<li>${action}</li>`).join('')}
                    </ul>
                </div>
            `;
        });
        
        content.innerHTML = html;
        modal.style.display = 'block';
    }
    
    getPriorityClass(score) {
        if (score >= 70) return 'high';
        if (score >= 40) return 'medium';
        return 'low';
    }
    
    closeModal(modalId) {
        document.getElementById(modalId).style.display = 'none';
    }
    
    async exportPDF() {
        try {
            this.showLoadingOverlay();
            
            const response = await fetch('/api/export/pdf', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    platform: this.filters.platform,
                    start_date: this.filters.startDate,
                    end_date: this.filters.endDate
                })
            });
            
            if (response.ok) {
                const blob = await response.blob();
                const url = window.URL.createObjectURL(blob);
                const a = document.createElement('a');
                a.href = url;
                a.download = `campaign_report_${this.filters.startDate}_to_${this.filters.endDate}.pdf`;
                document.body.appendChild(a);
                a.click();
                window.URL.revokeObjectURL(url);
                document.body.removeChild(a);
                
                this.showToast('PDF report downloaded successfully', 'success');
            } else {
                this.showToast('Error generating PDF report', 'error');
            }
            
        } catch (error) {
            console.error('Error exporting PDF:', error);
            this.showToast('Error generating PDF report', 'error');
        } finally {
            this.hideLoadingOverlay();
        }
    }
    
    showToast(message, type = 'info') {
        const container = document.getElementById('toastContainer');
        const toast = document.createElement('div');
        toast.className = `toast ${type}`;
        
        const icon = type === 'success' ? 'check-circle' : 
                    type === 'error' ? 'exclamation-circle' : 
                    type === 'warning' ? 'exclamation-triangle' : 'info-circle';
        
        toast.innerHTML = `
            <i class="fas fa-${icon}"></i>
            <span>${message}</span>
        `;
        
        container.appendChild(toast);
        
        // Auto remove after 5 seconds
        setTimeout(() => {
            if (toast.parentNode) {
                toast.parentNode.removeChild(toast);
            }
        }, 5000);
    }
    
    showLoadingOverlay() {
        document.getElementById('loadingOverlay').style.display = 'flex';
    }
    
    hideLoadingOverlay() {
        document.getElementById('loadingOverlay').style.display = 'none';
    }
    
    formatCurrency(amount) {
        return new Intl.NumberFormat('en-US', {
            style: 'currency',
            currency: 'USD'
        }).format(amount);
    }
    
    formatNumber(number) {
        return new Intl.NumberFormat('en-US').format(number);
    }
    
    generateDateLabels(days) {
        const labels = [];
        const today = new Date();
        
        for (let i = days - 1; i >= 0; i--) {
            const date = new Date(today);
            date.setDate(date.getDate() - i);
            labels.push(date.toLocaleDateString('en-US', { month: 'short', day: 'numeric' }));
        }
        
        return labels;
    }
    
    generateMockTimeSeriesData(days, min, max) {
        const data = [];
        let lastValue = (min + max) / 2;
        
        for (let i = 0; i < days; i++) {
            // Add some randomness with trend
            const change = (Math.random() - 0.5) * (max - min) * 0.1;
            lastValue = Math.max(min, Math.min(max, lastValue + change));
            data.push(Math.round(lastValue * 100) / 100);
        }
        
        return data;
    }
}

// Initialize dashboard when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    window.dashboard = new CampaignDashboard();
});

// Add some utility CSS for small buttons
const style = document.createElement('style');
style.textContent = `
    .btn-sm {
        padding: 0.5rem 0.75rem;
        font-size: 0.8rem;
    }
    
    .recommendation-summary {
        background: var(--bg-tertiary);
        border-radius: 12px;
        padding: 1.5rem;
        margin-bottom: 2rem;
        border: 1px solid var(--border-color);
    }
    
    .recommendation-summary h4 {
        color: var(--text-primary);
        margin-bottom: 1rem;
        font-size: 1.2rem;
    }
    
    .recommendation-summary-text {
        color: var(--text-secondary);
        line-height: 1.6;
        margin-top: 1rem;
    }
    
    .campaign-name {
        font-weight: 500;
        color: var(--text-primary);
    }
`;
document.head.appendChild(style);
