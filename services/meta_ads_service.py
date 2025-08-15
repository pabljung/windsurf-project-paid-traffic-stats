import os
from facebook_business.api import FacebookAdsApi
from facebook_business.adobjects.adaccount import AdAccount
from facebook_business.adobjects.campaign import Campaign
from facebook_business.adobjects.adset import AdSet
from facebook_business.adobjects.ad import Ad
from facebook_business.exceptions import FacebookRequestError
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)

class MetaAdsService:
    def __init__(self):
        """Initialize Meta Ads service with API credentials"""
        self.api = None
        self.ad_account_id = os.getenv('META_AD_ACCOUNT_ID')
        self._initialize_api()
    
    def _initialize_api(self):
        """Initialize Meta Ads API"""
        try:
            app_id = os.getenv('META_APP_ID')
            app_secret = os.getenv('META_APP_SECRET')
            access_token = os.getenv('META_ACCESS_TOKEN')
            
            if app_id and app_secret and access_token:
                FacebookAdsApi.init(app_id, app_secret, access_token)
                self.api = FacebookAdsApi.get_default_api()
                logger.info("Meta Ads API initialized successfully")
            else:
                logger.warning("Meta Ads API credentials not found, using mock data")
                self.api = None
                
        except Exception as e:
            logger.error(f"Failed to initialize Meta Ads API: {e}")
            self.api = None
    
    def get_campaigns(self, start_date, end_date, campaign_type='all'):
        """Get campaign data from Meta Ads"""
        try:
            if not self.api or not self.ad_account_id:
                return self._get_mock_campaigns()
            
            ad_account = AdAccount(f'act_{self.ad_account_id}')
            
            # Define fields to retrieve
            fields = [
                'id',
                'name',
                'status',
                'objective',
                'created_time',
                'updated_time'
            ]
            
            # Define insights fields
            insights_fields = [
                'impressions',
                'clicks',
                'spend',
                'actions',
                'ctr',
                'cpc',
                'cost_per_action_type'
            ]
            
            # Get campaigns
            campaigns = ad_account.get_campaigns(fields=fields)
            
            campaign_data = []
            for campaign in campaigns:
                try:
                    # Get insights for each campaign
                    insights = campaign.get_insights(
                        fields=insights_fields,
                        params={
                            'time_range': {
                                'since': start_date,
                                'until': end_date
                            }
                        }
                    )
                    
                    if insights:
                        insight = insights[0]  # Get first insight record
                        
                        # Extract conversions from actions
                        conversions = 0
                        if 'actions' in insight:
                            for action in insight['actions']:
                                if action['action_type'] in ['purchase', 'lead', 'complete_registration']:
                                    conversions += int(action['value'])
                        
                        # Calculate CPA
                        cpa = 0
                        if conversions > 0:
                            cpa = float(insight.get('spend', 0)) / conversions
                        
                        campaign_info = {
                            'id': campaign['id'],
                            'name': campaign['name'],
                            'platform': 'meta',
                            'status': campaign['status'].lower(),
                            'type': campaign.get('objective', 'unknown').lower(),
                            'impressions': int(insight.get('impressions', 0)),
                            'clicks': int(insight.get('clicks', 0)),
                            'spend': float(insight.get('spend', 0)),
                            'conversions': conversions,
                            'ctr': float(insight.get('ctr', 0)),
                            'cpc': float(insight.get('cpc', 0)),
                            'cpa': cpa
                        }
                        
                        # Filter by campaign type if specified
                        if campaign_type == 'all' or campaign_info['type'] == campaign_type:
                            campaign_data.append(campaign_info)
                
                except Exception as e:
                    logger.error(f"Error processing campaign {campaign.get('id', 'unknown')}: {e}")
                    continue
            
            return campaign_data
            
        except FacebookRequestError as e:
            logger.error(f"Meta Ads API error: {e}")
            return self._get_mock_campaigns()
        except Exception as e:
            logger.error(f"Error fetching Meta Ads campaigns: {e}")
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
            if not self.api:
                return self._get_mock_campaign_details(campaign_id)
            
            campaign = Campaign(campaign_id)
            
            # Get campaign info
            campaign_info = campaign.api_get(fields=[
                'id',
                'name',
                'status',
                'objective',
                'daily_budget',
                'lifetime_budget',
                'bid_strategy',
                'created_time',
                'updated_time'
            ])
            
            # Get recent insights
            insights = campaign.get_insights(
                fields=[
                    'impressions',
                    'clicks',
                    'spend',
                    'actions',
                    'ctr',
                    'cpc',
                    'cost_per_action_type',
                    'reach',
                    'frequency'
                ],
                params={
                    'time_range': {
                        'since': (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d'),
                        'until': datetime.now().strftime('%Y-%m-%d')
                    }
                }
            )
            
            if insights:
                insight = insights[0]
                
                # Extract conversions
                conversions = 0
                if 'actions' in insight:
                    for action in insight['actions']:
                        if action['action_type'] in ['purchase', 'lead', 'complete_registration']:
                            conversions += int(action['value'])
                
                return {
                    'id': campaign_info['id'],
                    'name': campaign_info['name'],
                    'platform': 'meta',
                    'status': campaign_info['status'].lower(),
                    'type': campaign_info.get('objective', 'unknown').lower(),
                    'daily_budget': float(campaign_info.get('daily_budget', 0)) / 100,  # Convert from cents
                    'lifetime_budget': float(campaign_info.get('lifetime_budget', 0)) / 100,
                    'bid_strategy': campaign_info.get('bid_strategy', 'unknown'),
                    'impressions': int(insight.get('impressions', 0)),
                    'clicks': int(insight.get('clicks', 0)),
                    'spend': float(insight.get('spend', 0)),
                    'conversions': conversions,
                    'ctr': float(insight.get('ctr', 0)),
                    'cpc': float(insight.get('cpc', 0)),
                    'cpa': float(insight.get('spend', 0)) / conversions if conversions > 0 else 0,
                    'reach': int(insight.get('reach', 0)),
                    'frequency': float(insight.get('frequency', 0))
                }
            
            return None
            
        except Exception as e:
            logger.error(f"Error getting campaign details: {e}")
            return self._get_mock_campaign_details(campaign_id)
    
    def _get_mock_campaigns(self):
        """Return mock campaign data for testing"""
        return [
            {
                'id': 'meta_001',
                'name': 'Facebook Lead Generation',
                'platform': 'meta',
                'status': 'active',
                'type': 'lead_generation',
                'impressions': 28750,
                'clicks': 1456,
                'spend': 1876.32,
                'conversions': 123,
                'ctr': 5.06,
                'cpc': 1.29,
                'cpa': 15.25
            },
            {
                'id': 'meta_002',
                'name': 'Instagram Brand Awareness',
                'platform': 'meta',
                'status': 'active',
                'type': 'brand_awareness',
                'impressions': 67890,
                'clicks': 2134,
                'spend': 2543.67,
                'conversions': 89,
                'ctr': 3.14,
                'cpc': 1.19,
                'cpa': 28.58
            },
            {
                'id': 'meta_003',
                'name': 'Facebook Video Views',
                'platform': 'meta',
                'status': 'active',
                'type': 'video_views',
                'impressions': 45320,
                'clicks': 987,
                'spend': 987.45,
                'conversions': 45,
                'ctr': 2.18,
                'cpc': 1.00,
                'cpa': 21.94
            }
        ]
    
    def _get_mock_campaign_details(self, campaign_id):
        """Return mock campaign details for testing"""
        return {
            'id': campaign_id,
            'name': 'Facebook Lead Generation',
            'platform': 'meta',
            'status': 'active',
            'type': 'lead_generation',
            'daily_budget': 100.00,
            'lifetime_budget': 0,
            'bid_strategy': 'LOWEST_COST_WITHOUT_CAP',
            'impressions': 28750,
            'clicks': 1456,
            'spend': 1876.32,
            'conversions': 123,
            'ctr': 5.06,
            'cpc': 1.29,
            'cpa': 15.25,
            'reach': 24680,
            'frequency': 1.16
        }
