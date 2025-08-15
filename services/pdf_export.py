import os
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.graphics.shapes import Drawing
from reportlab.graphics.charts.linecharts import HorizontalLineChart
from reportlab.graphics.charts.barcharts import VerticalBarChart
from datetime import datetime
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend
import io
import base64
import logging

logger = logging.getLogger(__name__)

class PDFExportService:
    def __init__(self):
        """Initialize PDF export service"""
        self.styles = getSampleStyleSheet()
        self.custom_styles = self._create_custom_styles()
        
    def _create_custom_styles(self):
        """Create custom paragraph styles"""
        styles = {}
        
        # Title style
        styles['CustomTitle'] = ParagraphStyle(
            'CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            spaceAfter=30,
            textColor=colors.HexColor('#2c3e50'),
            alignment=1  # Center alignment
        )
        
        # Subtitle style
        styles['CustomSubtitle'] = ParagraphStyle(
            'CustomSubtitle',
            parent=self.styles['Heading2'],
            fontSize=16,
            spaceAfter=20,
            textColor=colors.HexColor('#34495e')
        )
        
        # Body text style
        styles['CustomBody'] = ParagraphStyle(
            'CustomBody',
            parent=self.styles['Normal'],
            fontSize=11,
            spaceAfter=12,
            textColor=colors.HexColor('#2c3e50')
        )
        
        return styles
    
    def generate_report(self, platform='all', start_date=None, end_date=None):
        """Generate PDF report for campaign data"""
        try:
            # Create filename with timestamp
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f'campaign_report_{platform}_{timestamp}.pdf'
            filepath = os.path.join('reports', filename)
            
            # Create reports directory if it doesn't exist
            os.makedirs('reports', exist_ok=True)
            
            # Create PDF document
            doc = SimpleDocTemplate(
                filepath,
                pagesize=A4,
                rightMargin=72,
                leftMargin=72,
                topMargin=72,
                bottomMargin=18
            )
            
            # Build content
            story = []
            
            # Add title
            title = f"Campaign Analytics Report"
            story.append(Paragraph(title, self.custom_styles['CustomTitle']))
            story.append(Spacer(1, 20))
            
            # Add report info
            report_info = f"""
            <b>Platform:</b> {platform.title()}<br/>
            <b>Date Range:</b> {start_date} to {end_date}<br/>
            <b>Generated:</b> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}<br/>
            """
            story.append(Paragraph(report_info, self.custom_styles['CustomBody']))
            story.append(Spacer(1, 30))
            
            # Add executive summary
            story.append(Paragraph("Executive Summary", self.custom_styles['CustomSubtitle']))
            
            # Get campaign data for the report
            campaign_data = self._get_report_data(platform, start_date, end_date)
            
            # Add summary metrics
            summary_data = [
                ['Metric', 'Value'],
                ['Total Campaigns', str(campaign_data['total_campaigns'])],
                ['Total Spend', f"${campaign_data['total_spend']:,.2f}"],
                ['Total Impressions', f"{campaign_data['total_impressions']:,}"],
                ['Total Clicks', f"{campaign_data['total_clicks']:,}"],
                ['Total Conversions', str(campaign_data['total_conversions'])],
                ['Average CTR', f"{campaign_data['avg_ctr']:.2f}%"],
                ['Average CPC', f"${campaign_data['avg_cpc']:.2f}"],
                ['Average CPA', f"${campaign_data['avg_cpa']:.2f}"]
            ]
            
            summary_table = Table(summary_data, colWidths=[2*inch, 2*inch])
            summary_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3498db')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 12),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            
            story.append(summary_table)
            story.append(Spacer(1, 30))
            
            # Add campaign details
            story.append(Paragraph("Campaign Performance Details", self.custom_styles['CustomSubtitle']))
            
            # Create campaign table
            campaign_table_data = [['Campaign Name', 'Platform', 'Impressions', 'Clicks', 'Spend', 'Conversions', 'CTR', 'CPC']]
            
            for campaign in campaign_data['campaigns'][:10]:  # Limit to top 10 campaigns
                campaign_table_data.append([
                    campaign['name'][:30] + '...' if len(campaign['name']) > 30 else campaign['name'],
                    campaign['platform'].title(),
                    f"{campaign['impressions']:,}",
                    f"{campaign['clicks']:,}",
                    f"${campaign['spend']:.2f}",
                    str(campaign['conversions']),
                    f"{campaign['ctr']:.2f}%",
                    f"${campaign['cpc']:.2f}"
                ])
            
            campaign_table = Table(campaign_table_data, colWidths=[2.2*inch, 0.8*inch, 0.8*inch, 0.8*inch, 0.8*inch, 0.8*inch, 0.6*inch, 0.6*inch])
            campaign_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2c3e50')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 9),
                ('FONTSIZE', (0, 1), (-1, -1), 8),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#ecf0f1')),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE')
            ]))
            
            story.append(campaign_table)
            story.append(Spacer(1, 30))
            
            # Add platform breakdown if 'all' platforms
            if platform == 'all' and len(campaign_data['platform_breakdown']) > 1:
                story.append(Paragraph("Platform Breakdown", self.custom_styles['CustomSubtitle']))
                
                platform_data = [['Platform', 'Campaigns', 'Spend', 'Conversions', 'Avg CPA']]
                for plat, data in campaign_data['platform_breakdown'].items():
                    platform_data.append([
                        plat.title(),
                        str(data['campaigns']),
                        f"${data['spend']:,.2f}",
                        str(data['conversions']),
                        f"${data['avg_cpa']:.2f}"
                    ])
                
                platform_table = Table(platform_data, colWidths=[1.5*inch, 1*inch, 1.5*inch, 1*inch, 1*inch])
                platform_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#e74c3c')),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, 0), 11),
                    ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                    ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#fadbd8')),
                    ('GRID', (0, 0), (-1, -1), 1, colors.black)
                ]))
                
                story.append(platform_table)
                story.append(Spacer(1, 30))
            
            # Add recommendations section
            story.append(Paragraph("Key Recommendations", self.custom_styles['CustomSubtitle']))
            
            recommendations = self._generate_report_recommendations(campaign_data)
            for i, rec in enumerate(recommendations, 1):
                story.append(Paragraph(f"{i}. {rec}", self.custom_styles['CustomBody']))
            
            story.append(Spacer(1, 20))
            
            # Add footer
            footer_text = f"Report generated by Campaign Analytics Dashboard on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
            story.append(Paragraph(footer_text, self.styles['Normal']))
            
            # Build PDF
            doc.build(story)
            
            logger.info(f"PDF report generated: {filepath}")
            return filepath
            
        except Exception as e:
            logger.error(f"Error generating PDF report: {e}")
            raise e
    
    def _get_report_data(self, platform, start_date, end_date):
        """Get campaign data for the report"""
        # This would normally fetch real data from the services
        # For now, return mock data
        
        mock_campaigns = [
            {
                'name': 'Search Campaign - Brand Terms',
                'platform': 'google',
                'impressions': 15420,
                'clicks': 1234,
                'spend': 2456.78,
                'conversions': 89,
                'ctr': 8.01,
                'cpc': 1.99,
                'cpa': 27.61
            },
            {
                'name': 'Facebook Lead Generation',
                'platform': 'meta',
                'impressions': 28750,
                'clicks': 1456,
                'spend': 1876.32,
                'conversions': 123,
                'ctr': 5.06,
                'cpc': 1.29,
                'cpa': 15.25
            },
            {
                'name': 'Display Campaign - Remarketing',
                'platform': 'google',
                'impressions': 45680,
                'clicks': 892,
                'spend': 1234.56,
                'conversions': 34,
                'ctr': 1.95,
                'cpc': 1.38,
                'cpa': 36.31
            }
        ]
        
        # Filter by platform
        if platform != 'all':
            mock_campaigns = [c for c in mock_campaigns if c['platform'] == platform]
        
        # Calculate aggregated metrics
        total_spend = sum(c['spend'] for c in mock_campaigns)
        total_impressions = sum(c['impressions'] for c in mock_campaigns)
        total_clicks = sum(c['clicks'] for c in mock_campaigns)
        total_conversions = sum(c['conversions'] for c in mock_campaigns)
        
        avg_ctr = (total_clicks / total_impressions * 100) if total_impressions > 0 else 0
        avg_cpc = (total_spend / total_clicks) if total_clicks > 0 else 0
        avg_cpa = (total_spend / total_conversions) if total_conversions > 0 else 0
        
        # Platform breakdown
        platform_breakdown = {}
        for campaign in mock_campaigns:
            plat = campaign['platform']
            if plat not in platform_breakdown:
                platform_breakdown[plat] = {
                    'campaigns': 0,
                    'spend': 0,
                    'conversions': 0,
                    'avg_cpa': 0
                }
            platform_breakdown[plat]['campaigns'] += 1
            platform_breakdown[plat]['spend'] += campaign['spend']
            platform_breakdown[plat]['conversions'] += campaign['conversions']
        
        # Calculate avg CPA for each platform
        for plat, data in platform_breakdown.items():
            if data['conversions'] > 0:
                data['avg_cpa'] = data['spend'] / data['conversions']
        
        return {
            'campaigns': mock_campaigns,
            'total_campaigns': len(mock_campaigns),
            'total_spend': total_spend,
            'total_impressions': total_impressions,
            'total_clicks': total_clicks,
            'total_conversions': total_conversions,
            'avg_ctr': avg_ctr,
            'avg_cpc': avg_cpc,
            'avg_cpa': avg_cpa,
            'platform_breakdown': platform_breakdown
        }
    
    def _generate_report_recommendations(self, campaign_data):
        """Generate recommendations for the report"""
        recommendations = []
        
        if campaign_data['avg_ctr'] < 2.0:
            recommendations.append("Improve ad copy and creative to increase average CTR above 2%")
        
        if campaign_data['avg_cpc'] > 2.0:
            recommendations.append("Optimize bidding strategies to reduce average CPC")
        
        if campaign_data['total_conversions'] == 0:
            recommendations.append("Review conversion tracking setup and landing page optimization")
        
        if campaign_data['avg_cpa'] > 50:
            recommendations.append("Focus on campaigns with lower CPA and pause underperforming campaigns")
        
        # Platform-specific recommendations
        if len(campaign_data['platform_breakdown']) > 1:
            best_platform = min(campaign_data['platform_breakdown'].items(), 
                              key=lambda x: x[1]['avg_cpa'] if x[1]['avg_cpa'] > 0 else float('inf'))
            recommendations.append(f"Consider allocating more budget to {best_platform[0].title()} campaigns (lower CPA)")
        
        if not recommendations:
            recommendations.append("Continue monitoring campaign performance and test new creative variations")
        
        return recommendations
