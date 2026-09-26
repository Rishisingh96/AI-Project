import logging
import uuid
from typing import List, Dict, Any, Optional
from datetime import datetime
from pydantic import BaseModel, EmailStr, ConfigDict

from Services.database import DatabaseManager, Candidate, JobMatch, Candidate as CandidateModel
from Services.resume_matcher import ResumeMatcher, ResumeMatchRequest

logger = logging.getLogger(__name__)


class CandidateInfo(BaseModel):
    """Candidate information"""
    name: str
    email: EmailStr
    phone: Optional[str] = None
    resume_text: str
    skills: List[str] = []
    experience_years: Optional[int] = None
    current_company: Optional[str] = None
    current_position: Optional[str] = None
    education: List[Dict[str, str]] = []
    
    model_config = ConfigDict(arbitrary_types_allowed=True)


class CandidateResponse(BaseModel):
    """Response for candidate operations"""
    candidate_id: str
    name: str
    email: str
    skills_count: int
    created_at: str
    
    model_config = ConfigDict(arbitrary_types_allowed=True)


class CandidateManager:
    """
    Manages candidate database operations
    Handles CRUD operations for candidates
    """
    
    def __init__(self, db_manager: DatabaseManager):
        """Initialize candidate manager"""
        self.db = db_manager
        self.resume_matcher = ResumeMatcher()
        logger.info("CandidateManager initialized")
    
    def add_candidate(self, candidate_info: CandidateInfo) -> CandidateResponse:
        """
        Add new candidate to database
        
        Args:
            candidate_info: Candidate information
            
        Returns:
            Created candidate response
        """
        try:
            session = self.db.get_db_session()
            
            # Generate unique ID
            candidate_id = f"cand_{uuid.uuid4().hex[:12]}"
            
            # Check if email already exists
            existing = session.query(CandidateModel).filter_by(email=candidate_info.email).first()
            if existing:
                logger.warning(f"Candidate already exists: {candidate_info.email}")
                return CandidateResponse(
                    candidate_id=existing.candidate_id,
                    name=existing.name,
                    email=existing.email,
                    skills_count=len(existing.skills) if existing.skills else 0,
                    created_at=existing.created_at.isoformat()
                )
            
            # Create new candidate
            candidate = CandidateModel(
                candidate_id=candidate_id,
                name=candidate_info.name,
                email=candidate_info.email,
                phone=candidate_info.phone,
                resume_text=candidate_info.resume_text,
                skills=candidate_info.skills,
                experience_years=candidate_info.experience_years,
                current_company=candidate_info.current_company,
                current_position=candidate_info.current_position,
                education=candidate_info.education
            )
            
            session.add(candidate)
            session.commit()
            
            logger.info(f"Candidate added: {candidate_id}")
            
            return CandidateResponse(
                candidate_id=candidate_id,
                name=candidate_info.name,
                email=candidate_info.email,
                skills_count=len(candidate_info.skills),
                created_at=datetime.utcnow().isoformat()
            )
        
        except Exception as e:
            logger.error(f"Error adding candidate: {str(e)}")
            raise
        finally:
            session.close()
    
    def get_candidate(self, candidate_id: str) -> Optional[CandidateInfo]:
        """
        Get candidate by ID
        
        Args:
            candidate_id: Candidate ID
            
        Returns:
            Candidate information
        """
        try:
            session = self.db.get_db_session()
            candidate = session.query(CandidateModel).filter_by(candidate_id=candidate_id).first()
            
            if not candidate:
                logger.warning(f"Candidate not found: {candidate_id}")
                return None
            
            return CandidateInfo(
                name=candidate.name,
                email=candidate.email,
                phone=candidate.phone,
                resume_text=candidate.resume_text,
                skills=candidate.skills or [],
                experience_years=candidate.experience_years,
                current_company=candidate.current_company,
                current_position=candidate.current_position,
                education=candidate.education or []
            )
        
        except Exception as e:
            logger.error(f"Error getting candidate: {str(e)}")
            return None
        finally:
            session.close()
    
    def get_all_candidates(self, limit: int = 100) -> List[CandidateResponse]:
        """
        Get all candidates
        
        Args:
            limit: Maximum number of candidates to return
            
        Returns:
            List of candidate responses
        """
        try:
            session = self.db.get_db_session()
            candidates = session.query(CandidateModel).limit(limit).all()
            
            return [
                CandidateResponse(
                    candidate_id=c.candidate_id,
                    name=c.name,
                    email=c.email,
                    skills_count=len(c.skills) if c.skills else 0,
                    created_at=c.created_at.isoformat()
                )
                for c in candidates
            ]
        
        except Exception as e:
            logger.error(f"Error getting candidates: {str(e)}")
            return []
        finally:
            session.close()
    
    def search_candidates(self, query: str) -> List[CandidateResponse]:
        """
        Search candidates by name or email
        
        Args:
            query: Search query
            
        Returns:
            List of matching candidates
        """
        try:
            session = self.db.get_db_session()
            candidates = session.query(CandidateModel).filter(
                (CandidateModel.name.ilike(f"%{query}%")) |
                (CandidateModel.email.ilike(f"%{query}%"))
            ).all()
            
            return [
                CandidateResponse(
                    candidate_id=c.candidate_id,
                    name=c.name,
                    email=c.email,
                    skills_count=len(c.skills) if c.skills else 0,
                    created_at=c.created_at.isoformat()
                )
                for c in candidates
            ]
        
        except Exception as e:
            logger.error(f"Error searching candidates: {str(e)}")
            return []
        finally:
            session.close()
    
    def update_candidate(self, candidate_id: str, candidate_info: CandidateInfo) -> bool:
        """
        Update candidate information
        
        Args:
            candidate_id: Candidate ID
            candidate_info: Updated candidate information
            
        Returns:
            Success status
        """
        try:
            session = self.db.get_db_session()
            candidate = session.query(CandidateModel).filter_by(candidate_id=candidate_id).first()
            
            if not candidate:
                logger.warning(f"Candidate not found: {candidate_id}")
                return False
            
            # Update fields
            candidate.name = candidate_info.name
            candidate.email = candidate_info.email
            candidate.phone = candidate_info.phone
            candidate.resume_text = candidate_info.resume_text
            candidate.skills = candidate_info.skills
            candidate.experience_years = candidate_info.experience_years
            candidate.current_company = candidate_info.current_company
            candidate.current_position = candidate_info.current_position
            candidate.education = candidate_info.education
            candidate.updated_at = datetime.utcnow()
            
            session.commit()
            logger.info(f"Candidate updated: {candidate_id}")
            return True
        
        except Exception as e:
            logger.error(f"Error updating candidate: {str(e)}")
            return False
        finally:
            session.close()
    
    def delete_candidate(self, candidate_id: str) -> bool:
        """
        Delete candidate
        
        Args:
            candidate_id: Candidate ID
            
        Returns:
            Success status
        """
        try:
            session = self.db.get_db_session()
            candidate = session.query(CandidateModel).filter_by(candidate_id=candidate_id).first()
            
            if not candidate:
                logger.warning(f"Candidate not found: {candidate_id}")
                return False
            
            session.delete(candidate)
            session.commit()
            logger.info(f"Candidate deleted: {candidate_id}")
            return True
        
        except Exception as e:
            logger.error(f"Error deleting candidate: {str(e)}")
            return False
        finally:
            session.close()
    
    def get_candidate_by_email(self, email: str) -> Optional[CandidateResponse]:
        """
        Get candidate by email
        
        Args:
            email: Candidate email
            
        Returns:
            Candidate response
        """
        try:
            session = self.db.get_db_session()
            candidate = session.query(CandidateModel).filter_by(email=email).first()
            
            if not candidate:
                return None
            
            return CandidateResponse(
                candidate_id=candidate.candidate_id,
                name=candidate.name,
                email=candidate.email,
                skills_count=len(candidate.skills) if candidate.skills else 0,
                created_at=candidate.created_at.isoformat()
            )
        
        except Exception as e:
            logger.error(f"Error getting candidate by email: {str(e)}")
            return None
        finally:
            session.close()
