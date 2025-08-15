from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Boolean, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import os
import logging

logger = logging.getLogger(__name__)

Base = declarative_base()

class Campaign(Base):
    __tablename__ = 'campaigns'
    
    id = Column(String, primary_key=True)
    name = Column(String(255), nullable=False)
    platform = Column(String(50), nullable=False)  # 'google' or 'meta'
    status = Column(String(50), nullable=False)
    campaign_type = Column(String(100))
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class CampaignMetrics(Base):
    __tablename__ = 'campaign_metrics'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    campaign_id = Column(String, nullable=False)
    date = Column(DateTime, nullable=False)
    impressions = Column(Integer, default=0)
    clicks = Column(Integer, default=0)
    spend = Column(Float, default=0.0)
    conversions = Column(Integer, default=0)
    ctr = Column(Float, default=0.0)
    cpc = Column(Float, default=0.0)
    cpa = Column(Float, default=0.0)
    created_at = Column(DateTime, default=datetime.utcnow)

class Recommendation(Base):
    __tablename__ = 'recommendations'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    campaign_id = Column(String, nullable=False)
    category = Column(String(100), nullable=False)
    recommendation_text = Column(Text, nullable=False)
    priority_score = Column(Integer, default=0)
    status = Column(String(50), default='pending')  # pending, implemented, dismissed
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

# Database configuration
DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///campaign_analytics.db')
engine = create_engine(DATABASE_URL, echo=False)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def init_db():
    """Initialize database tables"""
    try:
        Base.metadata.create_all(bind=engine)
        logger.info("Database tables created successfully")
    except Exception as e:
        logger.error(f"Error creating database tables: {e}")

def get_db():
    """Get database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def save_campaign_data(campaign_data):
    """Save campaign data to database"""
    try:
        db = SessionLocal()
        
        # Save or update campaign
        campaign = db.query(Campaign).filter(Campaign.id == campaign_data['id']).first()
        if not campaign:
            campaign = Campaign(
                id=campaign_data['id'],
                name=campaign_data['name'],
                platform=campaign_data['platform'],
                status=campaign_data['status'],
                campaign_type=campaign_data.get('type', 'unknown')
            )
            db.add(campaign)
        else:
            campaign.name = campaign_data['name']
            campaign.status = campaign_data['status']
            campaign.campaign_type = campaign_data.get('type', 'unknown')
            campaign.updated_at = datetime.utcnow()
        
        # Save metrics
        metrics = CampaignMetrics(
            campaign_id=campaign_data['id'],
            date=datetime.utcnow(),
            impressions=campaign_data.get('impressions', 0),
            clicks=campaign_data.get('clicks', 0),
            spend=campaign_data.get('spend', 0.0),
            conversions=campaign_data.get('conversions', 0),
            ctr=campaign_data.get('ctr', 0.0),
            cpc=campaign_data.get('cpc', 0.0),
            cpa=campaign_data.get('cpa', 0.0)
        )
        db.add(metrics)
        
        db.commit()
        logger.info(f"Saved campaign data for {campaign_data['id']}")
        
    except Exception as e:
        logger.error(f"Error saving campaign data: {e}")
        db.rollback()
    finally:
        db.close()

def save_recommendations(recommendations_data):
    """Save AI recommendations to database"""
    try:
        db = SessionLocal()
        
        campaign_id = recommendations_data['campaign_id']
        
        # Clear existing pending recommendations for this campaign
        db.query(Recommendation).filter(
            Recommendation.campaign_id == campaign_id,
            Recommendation.status == 'pending'
        ).delete()
        
        # Save new recommendations
        for rec in recommendations_data['recommendations']:
            for action in rec['actions']:
                recommendation = Recommendation(
                    campaign_id=campaign_id,
                    category=rec['category'],
                    recommendation_text=action,
                    priority_score=recommendations_data.get('priority_score', 0),
                    status='pending'
                )
                db.add(recommendation)
        
        db.commit()
        logger.info(f"Saved recommendations for campaign {campaign_id}")
        
    except Exception as e:
        logger.error(f"Error saving recommendations: {e}")
        db.rollback()
    finally:
        db.close()

def get_campaign_history(campaign_id, days=30):
    """Get historical metrics for a campaign"""
    try:
        db = SessionLocal()
        
        from datetime import timedelta
        start_date = datetime.utcnow() - timedelta(days=days)
        
        metrics = db.query(CampaignMetrics).filter(
            CampaignMetrics.campaign_id == campaign_id,
            CampaignMetrics.date >= start_date
        ).order_by(CampaignMetrics.date.desc()).all()
        
        return [
            {
                'date': m.date.isoformat(),
                'impressions': m.impressions,
                'clicks': m.clicks,
                'spend': m.spend,
                'conversions': m.conversions,
                'ctr': m.ctr,
                'cpc': m.cpc,
                'cpa': m.cpa
            }
            for m in metrics
        ]
        
    except Exception as e:
        logger.error(f"Error getting campaign history: {e}")
        return []
    finally:
        db.close()

def get_recommendations_by_campaign(campaign_id):
    """Get recommendations for a specific campaign"""
    try:
        db = SessionLocal()
        
        recommendations = db.query(Recommendation).filter(
            Recommendation.campaign_id == campaign_id,
            Recommendation.status == 'pending'
        ).order_by(Recommendation.priority_score.desc()).all()
        
        return [
            {
                'id': r.id,
                'category': r.category,
                'text': r.recommendation_text,
                'priority_score': r.priority_score,
                'created_at': r.created_at.isoformat()
            }
            for r in recommendations
        ]
        
    except Exception as e:
        logger.error(f"Error getting recommendations: {e}")
        return []
    finally:
        db.close()
