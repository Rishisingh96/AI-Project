# """
# Database Models for Stage 2
# Candidates, Email Templates, Email History, etc.
# """

# from sqlalchemy import create_engine, Column, String, Float, DateTime, Integer, Text, Boolean, JSON, ForeignKey
# from sqlalchemy.ext.declarative import declarative_base
# from sqlalchemy.orm import sessionmaker, relationship
# from datetime import datetime
# import logging

# logger = logging.getLogger(__name__)

# Base = declarative_base()


# class Candidate(Base):
#     """Candidate model"""
#     __tablename__ = "candidates"
    
#     candidate_id = Column(String, primary_key=True)
#     name = Column(String, nullable=False)
#     email = Column(String, unique=True, nullable=False)
#     phone = Column(String)
#     resume_text = Column(Text)
#     skills = Column(JSON)  # List of skills
#     experience_years = Column(Integer)
#     current_company = Column(String)
#     current_position = Column(String)
#     education = Column(JSON)
    
#     created_at = Column(DateTime, default=datetime.utcnow)
#     updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
#     # Relationships
#     email_history = relationship("EmailHistory", back_populates="candidate")
#     matches = relationship("JobMatch", back_populates="candidate")
    
#     def __repr__(self):
#         return f"<Candidate(id={self.candidate_id}, name={self.name}, email={self.email})>"


# class JobDescription(Base):
#     """Job Description model"""
#     __tablename__ = "job_descriptions"
    
#     jd_id = Column(String, primary_key=True)
#     company_name = Column(String, nullable=False)
#     job_title = Column(String, nullable=False)
#     job_description = Column(Text, nullable=False)
#     required_skills = Column(JSON)
#     job_level = Column(String)  # Junior, Mid, Senior
#     salary_range = Column(String)
#     location = Column(String)
#     job_type = Column(String)  # Full-time, Part-time, Contract
    
#     created_at = Column(DateTime, default=datetime.utcnow)
#     updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
#     # Relationships
#     matches = relationship("JobMatch", back_populates="job_description")
    
#     def __repr__(self):
#         return f"<JobDescription(id={self.jd_id}, title={self.job_title})>"


# class JobMatch(Base):
#     """Job Match record (Candidate vs JD matching)"""
#     __tablename__ = "job_matches"
    
#     match_id = Column(String, primary_key=True)
#     candidate_id = Column(String, ForeignKey("candidates.candidate_id"), nullable=False)
#     jd_id = Column(String, ForeignKey("job_descriptions.jd_id"), nullable=False)
    
#     overall_match_score = Column(Float)
#     fuzzy_match_score = Column(Float)
#     semantic_match_score = Column(Float)
#     matched_skills_count = Column(Integer)
#     missing_skills_count = Column(Integer)
#     matched_skills = Column(JSON)
#     missing_skills = Column(JSON)
#     match_summary = Column(Text)
    
#     matched_at = Column(DateTime, default=datetime.utcnow)
    
#     # Relationships
#     candidate = relationship("Candidate", back_populates="matches")
#     job_description = relationship("JobDescription", back_populates="matches")
    
#     def __repr__(self):
#         return f"<JobMatch(candidate={self.candidate_id}, jd={self.jd_id}, score={self.overall_match_score})>"


# class EmailTemplate(Base):
#     """Email Template model"""
#     __tablename__ = "email_templates"
    
#     template_id = Column(String, primary_key=True)
#     template_name = Column(String, nullable=False)
#     subject = Column(String, nullable=False)
#     body = Column(Text, nullable=False)
#     variables = Column(JSON)  # List of variable names
#     created_by = Column(String)
    
#     created_at = Column(DateTime, default=datetime.utcnow)
#     updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
#     # Relationships
#     emails_sent = relationship("EmailHistory", back_populates="template")
    
#     def __repr__(self):
#         return f"<EmailTemplate(id={self.template_id}, name={self.template_name})>"


# class EmailHistory(Base):
#     """Email sending history"""
#     __tablename__ = "email_history"
    
#     email_id = Column(String, primary_key=True)
#     candidate_id = Column(String, ForeignKey("candidates.candidate_id"), nullable=False)
#     jd_id = Column(String, ForeignKey("job_descriptions.jd_id"))
#     template_id = Column(String, ForeignKey("email_templates.template_id"))
    
#     sender_email = Column(String, nullable=False)
#     recipient_email = Column(String, nullable=False)
#     recipient_name = Column(String)
    
#     subject = Column(String)
#     body = Column(Text)
#     match_score = Column(Float)
    
#     status = Column(String, default="sent")  # sent, failed, opened, clicked
#     sent_at = Column(DateTime, default=datetime.utcnow)
#     opened_at = Column(DateTime)
#     clicked_at = Column(DateTime)
    
#     opens_count = Column(Integer, default=0)
#     clicks_count = Column(Integer, default=0)
    
#     # Relationships
#     candidate = relationship("Candidate", back_populates="email_history")
#     template = relationship("EmailTemplate", back_populates="emails_sent")
    
#     def __repr__(self):
#         return f"<EmailHistory(id={self.email_id}, to={self.recipient_email}, status={self.status})>"


# class UserEmailConfig(Base):
#     """User's email configuration"""
#     __tablename__ = "user_email_config"
    
#     config_id = Column(String, primary_key=True)
#     user_id = Column(String, nullable=False)
#     email_address = Column(String, nullable=False)
#     email_provider = Column(String)  # gmail, outlook
#     app_password_encrypted = Column(String)  # Encrypted password
#     sender_name = Column(String, default="Cold Email Agent")
    
#     is_active = Column(Boolean, default=True)
#     created_at = Column(DateTime, default=datetime.utcnow)
#     updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
#     def __repr__(self):
#         return f"<UserEmailConfig(user={self.user_id}, email={self.email_address})>"


# class CampaignAnalytics(Base):
#     """Campaign analytics and reports"""
#     __tablename__ = "campaign_analytics"
    
#     analytics_id = Column(String, primary_key=True)
#     user_id = Column(String, nullable=False)
    
#     total_emails_sent = Column(Integer, default=0)
#     total_emails_opened = Column(Integer, default=0)
#     total_emails_clicked = Column(Integer, default=0)
#     average_match_score = Column(Float, default=0.0)
    
#     top_skill_matches = Column(JSON)  # Most matched skills
#     top_company_matches = Column(JSON)  # Most matched companies
    
#     created_at = Column(DateTime, default=datetime.utcnow)
#     updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
#     def __repr__(self):
#         return f"<CampaignAnalytics(user={self.user_id}, emails_sent={self.total_emails_sent})>"


# class DatabaseManager:
#     """Database manager for SQLite"""
    
#     def __init__(self, db_url: str = "sqlite:///./ai_agent.db"):
#         """Initialize database"""
#         self.db_url = db_url
#         self.engine = create_engine(
#             db_url,
#             connect_args={"check_same_thread": False} if "sqlite" in db_url else {}
#         )
#         self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)
        
#         # Create tables
#         Base.metadata.create_all(bind=self.engine)
#         logger.info(f"Database initialized: {db_url}")
    
#     def get_db_session(self):
#         """Get database session"""
#         return self.SessionLocal()
    
#     def close(self):
#         """Close database connection"""
#         self.engine.dispose()
#         logger.info("Database connection closed")
