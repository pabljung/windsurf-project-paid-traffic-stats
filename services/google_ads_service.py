import os
from google.ads.googleads.client import GoogleAdsClient
from google.ads.googleads.errors import GoogleAdsException
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)

class GoogleAdsService:
    def __init__(self):
        """Initialize Google Ads service with API credentials"""
        self.client = None
        self.customer_id = os.getenv('GOOGLE_ADS_CUSTOMER_ID')
        self._initialize_client()
    
    def _initialize_client(self):
        """Initialize Google Ads API client"""
        try:
            # Create credentials dictionary
            credentials = {
                'developer_token': os.getenv('GOOGLE_ADS_DEVELOPER_TOKEN'),
                'client_id': os.getenv('GOOGLE_ADS_CLIENT_ID'),
                'client_secret': os.getenv('GOOGLE_ADS_CLIENT_SECRET'),
                'refresh_token': os.getenv('GOOGLE_ADS_REFRESH_TOKEN'),
                'use_proto_plus': True
            }
            
            self.client = GoogleAdsClient.load_from_dict(credentials)
            logger.info("Google Ads client initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize Google Ads client: {e}")
            # Use mock data if API is not available
            self.client = None
    
    def get_campaigns(self, start_date, end_date, campaign_type='all'):
        """Get campaign data from Google Ads"""
        try:
            if not self.client:
                return self._get_mock_campaigns()
            
            ga_service = self.client.get_service("GoogleAdsService")
            
            # Build query based on filters
            query = f"""
                SELECT
                    campaign.id,
                    campaign.name,
                    campaign.status,
                    campaign.advertising_channel_type,
                    metrics.impressions,
                    metrics.clicks,
                    metrics.cost_micros,
                    metrics.conversions,
                    metrics.ctr,
                    metrics.average_cpc,
                    metrics.cost_per_conversion
                FROM campaign
                WHERE segments.date BETWEEN '{start_date}' AND '{end_date}'
            """
            
            if campaign_type != 'all':
                campaign_type_map = {
                    'search': 'SEARCH',
                    'display': 'DISPLAY',
                    'shopping': 'SHOPPING',
                    'video': 'VIDEO'
                }
                if campaign_type in campaign_type_map:
                    query += f" AND campaign.advertising_channel_type = '{campaign_type_map[campaign_type]}'"
            
            response = ga_service.search(customer_id=self.customer_id, query=query)
            
            campaigns = []
            for row in response:
                campaign = {
                    'id': row.campaign.id,
                    'name': row.campaign.name,
                    'platform': 'google',
                    'status': row.campaign.status.name,
                    'type': row.campaign.advertising_channel_type.name.lower(),
                    'impressions': row.metrics.impressions,
                    'clicks': row.metrics.clicks,
                    'spend': row.metrics.cost_micros / 1000000,  # Convert from micros
                    'conversions': row.metrics.conversions,
                    'ctr': row.metrics.ctr * 100,  # Convert to percentage
                    'cpc': row.metrics.average_cpc / 1000000,  # Convert from micros
                    'cpa': row.metrics.cost_per_conversion / 1000000 if row.metrics.cost_per_conversion else 0
                }
                campaigns.append(campaign)
            
            return campaigns
            
        except GoogleAdsException as ex:
            logger.error(f"Google Ads API error: {ex}")
            return self._get_mock_campaigns()
        except Exception as e:
            logger.error(f"Error fetching Google Ads campaigns: {e}")
            return self._get_mock_campaigns()
    
    def get_aggregated_metrics(self, start_date, end_date):
        """Get aggregated metrics for the specified date range"""
        try:
            campaigns = self.get_campaigns(start_date, end_date)
            
            metrics = {
                'spend': sum(c['spend'] for c in campaigns),
                'impressions': sum(c['impressions'] for c in campaigns),
                'clicks': sum(c['clicks'] for c in campaigns),
                'conversions': sum(c['conversions'] for c in campaigns)
            }
            
            return metrics
            
        except Exception as e:
            logger.error(f"Error getting aggregated metrics: {e}")
            return {'spend': 0, 'impressions': 0, 'clicks': 0, 'conversions': 0}
    
    def get_campaign_details(self, campaign_id):
        """Get detailed data for a specific campaign"""
        try:
            if not self.client:
                return self._get_mock_campaign_details(campaign_id)
            
            ga_service = self.client.get_service("GoogleAdsService")
            
            query = f"""
                SELECT
                    campaign.id,
                    campaign.name,
                    campaign.status,
                    campaign.advertising_channel_type,
                    campaign.budget,
                    campaign.bidding_strategy_type,
                    metrics.impressions,
                    metrics.clicks,
                    metrics.cost_micros,
                    metrics.conversions,
                    metrics.ctr,
                    metrics.average_cpc,
                    metrics.cost_per_conversion,
                    metrics.search_impression_share,
                    metrics.search_budget_lost_impression_share
                FROM campaign
                WHERE campaign.id = {campaign_id}
            """
            
            response = ga_service.search(customer_id=self.customer_id, query=query)
            
            for row in response:
                return {
                    'id': row.campaign.id,
                    'name': row.campaign.name,
                    'platform': 'google',
                    'status': row.campaign.status.name,
                    'type': row.campaign.advertising_channel_type.name.lower(),
                    'budget': row.campaign.budget,
                    'bidding_strategy': row.campaign.bidding_strategy_type.name,
                    'impressions': row.metrics.impressions,
                    'clicks': row.metrics.clicks,
                    'spend': row.metrics.cost_micros / 1000000,
                    'conversions': row.metrics.conversions,
                    'ctr': row.metrics.ctr * 100,
                    'cpc': row.metrics.average_cpc / 1000000,
                    'cpa': row.metrics.cost_per_conversion / 1000000 if row.metrics.cost_per_conversion else 0,
                    'impression_share': row.metrics.search_impression_share * 100,
                    'budget_lost_impression_share': row.metrics.search_budget_lost_impression_share * 100
                }
            
            return None
            
        except Exception as e:
            logger.error(f"Error getting campaign details: {e}")
            return self._get_mock_campaign_details(campaign_id)
    
    def _get_mock_campaigns(self):
        """Return mock campaign data for testing"""
        return [
            {
                'id': 'google_001',
                'name': 'Search Campaign - Brand Terms',
                'platform': 'google',
                'status': 'ENABLED',
                'type': 'search',
                'impressions': 15420,
                'clicks': 1234,
                'spend': 2456.78,
                'conversions': 89,
                'ctr': 8.01,
                'cpc': 1.99,
                'cpa': 27.61
            },
            {
                'id': 'google_002',
                'name': 'Display Campaign - Remarketing',
                'platform': 'google',
                'status': 'ENABLED',
                'type': 'display',
                'impressions': 45680,
                'clicks': 892,
                'spend': 1234.56,
                'conversions': 34,
                'ctr': 1.95,
                'cpc': 1.38,
                'cpa': 36.31
            },
            {
                'id': 'google_003',
                'name': 'Shopping Campaign - Products',
                'platform': 'google',
                'status': 'ENABLED',
                'type': 'shopping',
                'impressions': 23450,
                'clicks': 567,
                'spend': 1876.43,
                'conversions': 78,
                'ctr': 2.42,
                'cpc': 3.31,
                'cpa': 24.06
            }
        ]
    
    def _get_mock_campaign_details(self, campaign_id):
        """Return mock campaign details for testing"""
        return {
            'id': campaign_id,
            'name': 'Search Campaign - Brand Terms',
            'platform': 'google',
            'status': 'ENABLED',
            'type': 'search',
            'budget': 5000.00,
            'bidding_strategy': 'TARGET_CPA',
            'impressions': 15420,
            'clicks': 1234,
            'spend': 2456.78,
            'conversions': 89,
            'ctr': 8.01,
            'cpc': 1.99,
            'cpa': 27.61,
            'impression_share': 85.2,
            'budget_lost_impression_share': 12.3
        }
