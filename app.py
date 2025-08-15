from flask import Flask, render_template, jsonify, request, send_file
from flask_cors import CORS
from datetime import datetime, timedelta
import os
from dotenv import load_dotenv
import logging
from services.google_ads_service import GoogleAdsService
from services.meta_ads_service import MetaAdsService
from services.ai_recommendations import AIRecommendationService
from services.pdf_export import PDFExportService
from models.database import init_db
from utils.auth import require_auth

# Load environment variables
load_dotenv()

# Initialize Flask app
app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'your-secret-key-here')
CORS(app)

# Initialize services
google_ads_service = GoogleAdsService()
meta_ads_service = MetaAdsService()
ai_service = AIRecommendationService()
pdf_service = PDFExportService()

# Initialize database
init_db()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@app.route('/')
def dashboard():
    """Main dashboard page"""
    return render_template('dashboard.html')

@app.route('/api/campaigns')
def get_campaigns():
    """Get campaign data with filters"""
    try:
        platform = request.args.get('platform', 'all')
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        campaign_type = request.args.get('campaign_type', 'all')
        
        # Set default date range if not provided
        if not start_date:
            start_date = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')
        if not end_date:
            end_date = datetime.now().strftime('%Y-%m-%d')
        
        campaigns = []
        
        # Fetch Google Ads data
        if platform in ['all', 'google']:
            try:
                google_campaigns = google_ads_service.get_campaigns(
                    start_date=start_date,
                    end_date=end_date,
                    campaign_type=campaign_type
                )
                campaigns.extend(google_campaigns)
            except Exception as e:
                logger.error(f"Error fetching Google Ads data: {e}")
        
        # Fetch Meta Ads data
        if platform in ['all', 'meta']:
            try:
                meta_campaigns = meta_ads_service.get_campaigns(
                    start_date=start_date,
                    end_date=end_date,
                    campaign_type=campaign_type
                )
                campaigns.extend(meta_campaigns)
            except Exception as e:
                logger.error(f"Error fetching Meta Ads data: {e}")
        
        return jsonify({
            'success': True,
            'data': campaigns,
            'total_campaigns': len(campaigns)
        })
        
    except Exception as e:
        logger.error(f"Error in get_campaigns: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/metrics')
def get_metrics():
    """Get aggregated metrics"""
    try:
        platform = request.args.get('platform', 'all')
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        
        if not start_date:
            start_date = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')
        if not end_date:
            end_date = datetime.now().strftime('%Y-%m-%d')
        
        metrics = {
            'total_spend': 0,
            'total_impressions': 0,
            'total_clicks': 0,
            'total_conversions': 0,
            'avg_cpc': 0,
            'avg_ctr': 0,
            'avg_cpa': 0,
            'platform_breakdown': {}
        }
        
        # Aggregate metrics from both platforms
        if platform in ['all', 'google']:
            google_metrics = google_ads_service.get_aggregated_metrics(start_date, end_date)
            metrics['total_spend'] += google_metrics.get('spend', 0)
            metrics['total_impressions'] += google_metrics.get('impressions', 0)
            metrics['total_clicks'] += google_metrics.get('clicks', 0)
            metrics['total_conversions'] += google_metrics.get('conversions', 0)
            metrics['platform_breakdown']['google'] = google_metrics
        
        if platform in ['all', 'meta']:
            meta_metrics = meta_ads_service.get_aggregated_metrics(start_date, end_date)
            metrics['total_spend'] += meta_metrics.get('spend', 0)
            metrics['total_impressions'] += meta_metrics.get('impressions', 0)
            metrics['total_clicks'] += meta_metrics.get('clicks', 0)
            metrics['total_conversions'] += meta_metrics.get('conversions', 0)
            metrics['platform_breakdown']['meta'] = meta_metrics
        
        # Calculate averages
        if metrics['total_clicks'] > 0:
            metrics['avg_cpc'] = metrics['total_spend'] / metrics['total_clicks']
        if metrics['total_impressions'] > 0:
            metrics['avg_ctr'] = (metrics['total_clicks'] / metrics['total_impressions']) * 100
        if metrics['total_conversions'] > 0:
            metrics['avg_cpa'] = metrics['total_spend'] / metrics['total_conversions']
        
        return jsonify({
            'success': True,
            'data': metrics
        })
        
    except Exception as e:
        logger.error(f"Error in get_metrics: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/optimize', methods=['POST'])
def optimize_campaign():
    """Get AI-powered campaign optimization recommendations"""
    try:
        data = request.get_json()
        campaign_id = data.get('campaign_id')
        platform = data.get('platform')
        
        if not campaign_id or not platform:
            return jsonify({'success': False, 'error': 'Campaign ID and platform are required'}), 400
        
        # Get campaign data
        if platform == 'google':
            campaign_data = google_ads_service.get_campaign_details(campaign_id)
        elif platform == 'meta':
            campaign_data = meta_ads_service.get_campaign_details(campaign_id)
        else:
            return jsonify({'success': False, 'error': 'Invalid platform'}), 400
        
        # Generate AI recommendations
        recommendations = ai_service.generate_recommendations(campaign_data, platform)
        
        return jsonify({
            'success': True,
            'data': recommendations
        })
        
    except Exception as e:
        logger.error(f"Error in optimize_campaign: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/export/pdf', methods=['POST'])
def export_pdf():
    """Export campaign report as PDF"""
    try:
        data = request.get_json()
        platform = data.get('platform', 'all')
        start_date = data.get('start_date')
        end_date = data.get('end_date')
        
        if not start_date:
            start_date = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')
        if not end_date:
            end_date = datetime.now().strftime('%Y-%m-%d')
        
        # Generate PDF report
        pdf_path = pdf_service.generate_report(
            platform=platform,
            start_date=start_date,
            end_date=end_date
        )
        
        return send_file(
            pdf_path,
            as_attachment=True,
            download_name=f'campaign_report_{start_date}_to_{end_date}.pdf',
            mimetype='application/pdf'
        )
        
    except Exception as e:
        logger.error(f"Error in export_pdf: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.errorhandler(404)
def not_found(error):
    return jsonify({'success': False, 'error': 'Endpoint not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'success': False, 'error': 'Internal server error'}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
