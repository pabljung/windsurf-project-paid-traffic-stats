import openai
import os
import json
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

class AIRecommendationService:
    def __init__(self):
        """Initialize AI recommendation service"""
        self.openai_api_key = os.getenv('OPENAI_API_KEY')
        if self.openai_api_key:
            openai.api_key = self.openai_api_key
        else:
            logger.warning("OpenAI API key not found, using rule-based recommendations")
    
    def generate_recommendations(self, campaign_data, platform):
        """Generate AI-powered campaign optimization recommendations"""
        try:
            if self.openai_api_key:
                return self._generate_ai_recommendations(campaign_data, platform)
            else:
                return self._generate_rule_based_recommendations(campaign_data, platform)
                
        except Exception as e:
            logger.error(f"Error generating recommendations: {e}")
            return self._generate_rule_based_recommendations(campaign_data, platform)
    
    def _generate_ai_recommendations(self, campaign_data, platform):
        """Generate recommendations using OpenAI GPT"""
        try:
            prompt = self._build_prompt(campaign_data, platform)
            
            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert digital marketing analyst specializing in campaign optimization for Google Ads and Meta Ads. Provide actionable, data-driven recommendations based on campaign performance metrics."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                max_tokens=1000,
                temperature=0.7
            )
            
            ai_response = response.choices[0].message.content
            
            # Parse AI response and structure it
            recommendations = self._parse_ai_response(ai_response, campaign_data)
            
            return recommendations
            
        except Exception as e:
            logger.error(f"Error with OpenAI API: {e}")
            return self._generate_rule_based_recommendations(campaign_data, platform)
    
    def _build_prompt(self, campaign_data, platform):
        """Build prompt for AI recommendation generation"""
        prompt = f"""
        Analyze the following {platform} campaign performance data and provide specific optimization recommendations:

        Campaign: {campaign_data.get('name', 'Unknown')}
        Platform: {platform}
        Campaign Type: {campaign_data.get('type', 'Unknown')}
        Status: {campaign_data.get('status', 'Unknown')}

        Performance Metrics:
        - Impressions: {campaign_data.get('impressions', 0):,}
        - Clicks: {campaign_data.get('clicks', 0):,}
        - Spend: ${campaign_data.get('spend', 0):,.2f}
        - Conversions: {campaign_data.get('conversions', 0)}
        - CTR: {campaign_data.get('ctr', 0):.2f}%
        - CPC: ${campaign_data.get('cpc', 0):.2f}
        - CPA: ${campaign_data.get('cpa', 0):.2f}
        """
        
        if platform == 'google':
            prompt += f"""
        - Impression Share: {campaign_data.get('impression_share', 0):.1f}%
        - Budget Lost Impression Share: {campaign_data.get('budget_lost_impression_share', 0):.1f}%
        - Current Budget: ${campaign_data.get('budget', 0):,.2f}
        - Bidding Strategy: {campaign_data.get('bidding_strategy', 'Unknown')}
            """
        elif platform == 'meta':
            prompt += f"""
        - Reach: {campaign_data.get('reach', 0):,}
        - Frequency: {campaign_data.get('frequency', 0):.2f}
        - Daily Budget: ${campaign_data.get('daily_budget', 0):,.2f}
        - Bid Strategy: {campaign_data.get('bid_strategy', 'Unknown')}
            """
        
        prompt += """

        Please provide specific, actionable recommendations in the following categories:
        1. Budget Optimization
        2. Bidding Strategy
        3. Targeting Improvements
        4. Creative/Ad Copy Suggestions
        5. Performance Improvements

        Format your response as structured recommendations with clear action items and expected impact.
        """
        
        return prompt
    
    def _parse_ai_response(self, ai_response, campaign_data):
        """Parse AI response into structured recommendations"""
        recommendations = {
            'campaign_id': campaign_data.get('id'),
            'campaign_name': campaign_data.get('name'),
            'generated_at': datetime.now().isoformat(),
            'recommendations': [],
            'priority_score': self._calculate_priority_score(campaign_data),
            'summary': ai_response[:200] + "..." if len(ai_response) > 200 else ai_response
        }
        
        # Extract specific recommendations from AI response
        lines = ai_response.split('\n')
        current_category = None
        current_recommendation = None
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
                
            # Check if it's a category header
            if any(keyword in line.lower() for keyword in ['budget', 'bidding', 'targeting', 'creative', 'performance']):
                if current_recommendation:
                    recommendations['recommendations'].append(current_recommendation)
                current_category = line
                current_recommendation = {
                    'category': current_category,
                    'actions': [],
                    'impact': 'medium'
                }
            elif current_recommendation and (line.startswith('-') or line.startswith('•') or line.startswith('*')):
                action = line.lstrip('-•* ').strip()
                if action:
                    current_recommendation['actions'].append(action)
        
        # Add the last recommendation
        if current_recommendation:
            recommendations['recommendations'].append(current_recommendation)
        
        # If no structured recommendations found, create generic ones
        if not recommendations['recommendations']:
            recommendations['recommendations'] = self._generate_rule_based_recommendations(campaign_data, campaign_data.get('platform', 'unknown'))['recommendations']
        
        return recommendations
    
    def _generate_rule_based_recommendations(self, campaign_data, platform):
        """Generate recommendations using rule-based logic"""
        recommendations = {
            'campaign_id': campaign_data.get('id'),
            'campaign_name': campaign_data.get('name'),
            'generated_at': datetime.now().isoformat(),
            'recommendations': [],
            'priority_score': self._calculate_priority_score(campaign_data),
            'summary': 'Rule-based recommendations generated based on campaign performance metrics.'
        }
        
        ctr = campaign_data.get('ctr', 0)
        cpc = campaign_data.get('cpc', 0)
        cpa = campaign_data.get('cpa', 0)
        conversions = campaign_data.get('conversions', 0)
        spend = campaign_data.get('spend', 0)
        
        # Budget optimization recommendations
        budget_rec = {
            'category': 'Budget Optimization',
            'actions': [],
            'impact': 'high'
        }
        
        if platform == 'google' and campaign_data.get('budget_lost_impression_share', 0) > 10:
            budget_rec['actions'].append(f"Increase budget by 20-30% to capture lost impression share ({campaign_data.get('budget_lost_impression_share', 0):.1f}%)")
        elif spend > 0 and conversions == 0:
            budget_rec['actions'].append("Consider reducing budget until conversion tracking is optimized")
        elif cpa > 0 and cpa < 50:  # Good CPA
            budget_rec['actions'].append("Consider increasing budget to scale successful campaign")
        
        if budget_rec['actions']:
            recommendations['recommendations'].append(budget_rec)
        
        # Performance optimization recommendations
        performance_rec = {
            'category': 'Performance Improvements',
            'actions': [],
            'impact': 'high'
        }
        
        if ctr < 2.0:
            performance_rec['actions'].append("Improve ad copy and headlines to increase CTR (currently {:.2f}%)".format(ctr))
            performance_rec['actions'].append("Test new ad creative variations")
        
        if cpc > 3.0:
            performance_rec['actions'].append("Optimize bidding strategy to reduce CPC (currently ${:.2f})".format(cpc))
            performance_rec['actions'].append("Review and refine keyword targeting")
        
        if conversions == 0 and spend > 100:
            performance_rec['actions'].append("Review conversion tracking setup")
            performance_rec['actions'].append("Analyze landing page performance and user experience")
        
        if performance_rec['actions']:
            recommendations['recommendations'].append(performance_rec)
        
        # Targeting recommendations
        targeting_rec = {
            'category': 'Targeting Improvements',
            'actions': [],
            'impact': 'medium'
        }
        
        if platform == 'meta' and campaign_data.get('frequency', 0) > 3:
            targeting_rec['actions'].append("Expand audience to reduce frequency (currently {:.2f})".format(campaign_data.get('frequency', 0)))
        
        if ctr > 5.0:  # High CTR suggests good targeting
            targeting_rec['actions'].append("Create lookalike audiences based on current high-performing segments")
        else:
            targeting_rec['actions'].append("Refine audience targeting to improve relevance")
            targeting_rec['actions'].append("Test different demographic and interest segments")
        
        if targeting_rec['actions']:
            recommendations['recommendations'].append(targeting_rec)
        
        # Bidding strategy recommendations
        bidding_rec = {
            'category': 'Bidding Strategy',
            'actions': [],
            'impact': 'medium'
        }
        
        if conversions > 30:  # Enough conversion data
            bidding_rec['actions'].append("Consider switching to automated bidding (Target CPA or Target ROAS)")
        elif conversions < 5 and spend > 200:
            bidding_rec['actions'].append("Switch to manual CPC bidding for better control")
        
        if platform == 'google' and campaign_data.get('impression_share', 0) < 50:
            bidding_rec['actions'].append("Increase bids to improve impression share")
        
        if bidding_rec['actions']:
            recommendations['recommendations'].append(bidding_rec)
        
        return recommendations
    
    def _calculate_priority_score(self, campaign_data):
        """Calculate priority score for recommendations based on campaign performance"""
        score = 0
        
        # High spend campaigns get higher priority
        spend = campaign_data.get('spend', 0)
        if spend > 1000:
            score += 30
        elif spend > 500:
            score += 20
        elif spend > 100:
            score += 10
        
        # Poor performance increases priority
        ctr = campaign_data.get('ctr', 0)
        if ctr < 1.0:
            score += 25
        elif ctr < 2.0:
            score += 15
        
        cpa = campaign_data.get('cpa', 0)
        if cpa > 100:
            score += 20
        elif cpa > 50:
            score += 10
        
        # No conversions with significant spend
        if campaign_data.get('conversions', 0) == 0 and spend > 100:
            score += 35
        
        # Budget lost impression share (Google Ads)
        budget_lost = campaign_data.get('budget_lost_impression_share', 0)
        if budget_lost > 20:
            score += 20
        elif budget_lost > 10:
            score += 10
        
        return min(score, 100)  # Cap at 100
