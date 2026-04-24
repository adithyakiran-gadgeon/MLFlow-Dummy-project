"""
Session Manager
Manages summarization sessions with tracking, persistence, and analysis.
Enables multi-turn interactions with coherent context and history.
"""

import json
import logging
import uuid
from typing import Optional, List, Dict, Any
from datetime import datetime, timedelta
from pathlib import Path
import mlflow

logger = logging.getLogger(__name__)


class SessionMetrics:
    """Metrics for a single session."""
    
    def __init__(self):
        self.total_summarizations = 0
        self.total_input_tokens = 0
        self.total_output_tokens = 0
        self.total_duration_ms = 0
        self.average_duration_ms = 0
        self.summarizations_by_style = {}
        self.errors = 0
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "total_summarizations": self.total_summarizations,
            "total_input_tokens": self.total_input_tokens,
            "total_output_tokens": self.total_output_tokens,
            "total_duration_ms": self.total_duration_ms,
            "average_duration_ms": self.average_duration_ms,
            "summarizations_by_style": self.summarizations_by_style,
            "errors": self.errors,
        }


class SummarizationRecord:
    """Record of a single summarization within a session."""
    
    def __init__(
        self,
        text: str,
        summary: str,
        style: str,
        prompt_name: str,
        prompt_version: int,
        input_tokens: int,
        output_tokens: int,
        duration_ms: float,
        model_id: str,
    ):
        self.id = str(uuid.uuid4())
        self.timestamp = datetime.utcnow().isoformat()
        self.text = text
        self.summary = summary
        self.style = style
        self.prompt_name = prompt_name
        self.prompt_version = prompt_version
        self.input_tokens = input_tokens
        self.output_tokens = output_tokens
        self.duration_ms = duration_ms
        self.model_id = model_id
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "id": self.id,
            "timestamp": self.timestamp,
            "text": self.text,
            "summary": self.summary,
            "style": self.style,
            "prompt_name": self.prompt_name,
            "prompt_version": self.prompt_version,
            "input_tokens": self.input_tokens,
            "output_tokens": self.output_tokens,
            "duration_ms": self.duration_ms,
            "model_id": self.model_id,
        }


class Session:
    """Represents a summarization session."""
    
    def __init__(
        self,
        session_id: Optional[str] = None,
        user: Optional[str] = None,
        model_id: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ):
        self.session_id = session_id or str(uuid.uuid4())
        self.user = user or "anonymous"
        self.model_id = model_id or "unknown"
        self.created_at = datetime.utcnow().isoformat()
        self.updated_at = self.created_at
        self.metadata = metadata or {}
        
        self.records: List[SummarizationRecord] = []
        self.metrics = SessionMetrics()
        
        self.is_active = True
        self.ended_at: Optional[str] = None
    
    def add_record(self, record: SummarizationRecord) -> None:
        """Add a summarization record to the session.
        
        Args:
            record: SummarizationRecord to add
        """
        self.records.append(record)
        self.updated_at = datetime.utcnow().isoformat()
        self._update_metrics()
    
    def _update_metrics(self) -> None:
        """Update session metrics based on records."""
        self.metrics.total_summarizations = len(self.records)
        self.metrics.total_input_tokens = sum(r.input_tokens for r in self.records)
        self.metrics.total_output_tokens = sum(r.output_tokens for r in self.records)
        self.metrics.total_duration_ms = sum(r.duration_ms for r in self.records)
        
        if self.metrics.total_summarizations > 0:
            self.metrics.average_duration_ms = (
                self.metrics.total_duration_ms / self.metrics.total_summarizations
            )
        
        # Update summarizations by style
        self.metrics.summarizations_by_style = {}
        for record in self.records:
            style = record.style
            self.metrics.summarizations_by_style[style] = (
                self.metrics.summarizations_by_style.get(style, 0) + 1
            )
    
    def end_session(self) -> None:
        """End the session."""
        self.is_active = False
        self.ended_at = datetime.utcnow().isoformat()
        self.updated_at = self.ended_at
    
    def get_duration(self) -> timedelta:
        """Get session duration.
        
        Returns:
            timedelta of session duration
        """
        end_time = (
            datetime.fromisoformat(self.ended_at)
            if self.ended_at
            else datetime.utcnow()
        )
        return end_time - datetime.fromisoformat(self.created_at)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "session_id": self.session_id,
            "user": self.user,
            "model_id": self.model_id,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
            "ended_at": self.ended_at,
            "is_active": self.is_active,
            "duration_seconds": self.get_duration().total_seconds(),
            "metadata": self.metadata,
            "metrics": self.metrics.to_dict(),
            "records_count": len(self.records),
        }


class SessionManager:
    """Manages session lifecycle and persistence."""
    
    def __init__(
        self,
        tracking_uri: str = "http://localhost:5000",
        sessions_dir: Optional[Path] = None,
    ):
        """Initialize session manager.
        
        Args:
            tracking_uri: MLflow tracking server URI
            sessions_dir: Directory for persisting sessions
        """
        mlflow.set_tracking_uri(tracking_uri)
        self.tracking_uri = tracking_uri
        
        self.sessions_dir = sessions_dir or Path.home() / ".mlflow_sessions"
        self.sessions_dir.mkdir(parents=True, exist_ok=True)
        
        self.sessions: Dict[str, Session] = {}
        self.current_session: Optional[Session] = None
        
        # Load persisted sessions
        self._load_sessions()
        
        logger.info(f"SessionManager initialized with tracking URI: {tracking_uri}")
    
    def create_session(
        self,
        user: Optional[str] = None,
        model_id: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> Session:
        """Create a new session.
        
        Args:
            user: User identifier
            model_id: LLM model being used
            metadata: Additional metadata
        
        Returns:
            New Session object
        """
        session = Session(user=user, model_id=model_id, metadata=metadata)
        self.sessions[session.session_id] = session
        self.current_session = session
        
        # Log to MLflow
        with mlflow.start_run(run_name=f"session_created_{session.session_id}") as run:
            mlflow.log_param("session_id", session.session_id)
            mlflow.log_param("user", user)
            mlflow.log_param("model_id", model_id)
            mlflow.log_dict(session.to_dict(), artifact_path="session_metadata.json")
            mlflow.set_tag("session", "true")
            mlflow.set_tag("event", "session_created")
        
        logger.info(f"Created session {session.session_id} for user {user}")
        return session
    
    def get_session(self, session_id: str) -> Optional[Session]:
        """Get a session by ID.
        
        Args:
            session_id: Session ID
        
        Returns:
            Session or None if not found
        """
        return self.sessions.get(session_id)
    
    def record_summarization(
        self,
        session_id: str,
        text: str,
        summary: str,
        style: str,
        prompt_name: str,
        prompt_version: int,
        input_tokens: int,
        output_tokens: int,
        duration_ms: float,
        model_id: str,
    ) -> Optional[SummarizationRecord]:
        """Record a summarization within a session.
        
        Args:
            session_id: Session ID
            text: Input text
            summary: Generated summary
            style: Summarization style
            prompt_name: Name of prompt used
            prompt_version: Version of prompt used
            input_tokens: Input tokens consumed
            output_tokens: Output tokens generated
            duration_ms: Duration in milliseconds
            model_id: Model ID used
        
        Returns:
            SummarizationRecord or None if session not found
        """
        session = self.get_session(session_id)
        
        if not session:
            logger.error(f"Session {session_id} not found")
            return None
        
        record = SummarizationRecord(
            text=text,
            summary=summary,
            style=style,
            prompt_name=prompt_name,
            prompt_version=prompt_version,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            duration_ms=duration_ms,
            model_id=model_id,
        )
        
        session.add_record(record)
        
        # Log to MLflow
        with mlflow.start_run(run_name=f"summarization_{session_id}") as run:
            mlflow.log_param("session_id", session_id)
            mlflow.log_param("record_id", record.id)
            mlflow.log_param("style", style)
            mlflow.log_param("prompt_name", prompt_name)
            mlflow.log_param("prompt_version", prompt_version)
            
            mlflow.log_metric("input_tokens", input_tokens)
            mlflow.log_metric("output_tokens", output_tokens)
            mlflow.log_metric("duration_ms", duration_ms)
            
            mlflow.log_text(text, artifact_path="input_text.txt")
            mlflow.log_text(summary, artifact_path="summary.txt")
            
            mlflow.set_tag("session_id", session_id)
            mlflow.set_tag("record_id", record.id)
        
        logger.info(
            f"Recorded summarization in session {session_id}, "
            f"tokens: {input_tokens}→{output_tokens}, duration: {duration_ms:.2f}ms"
        )
        
        return record
    
    def end_session(self, session_id: str) -> Optional[Session]:
        """End a session.
        
        Args:
            session_id: Session ID
        
        Returns:
            Ended Session or None if not found
        """
        session = self.get_session(session_id)
        
        if not session:
            logger.error(f"Session {session_id} not found")
            return None
        
        session.end_session()
        
        # Log to MLflow
        with mlflow.start_run(run_name=f"session_ended_{session_id}") as run:
            mlflow.log_param("session_id", session_id)
            mlflow.log_dict(session.to_dict(), artifact_path="session_final.json")
            
            # Log metrics
            metrics = session.metrics
            mlflow.log_metric("total_summarizations", metrics.total_summarizations)
            mlflow.log_metric("total_input_tokens", metrics.total_input_tokens)
            mlflow.log_metric("total_output_tokens", metrics.total_output_tokens)
            mlflow.log_metric("total_duration_ms", metrics.total_duration_ms)
            
            mlflow.set_tag("session_id", session_id)
            mlflow.set_tag("event", "session_ended")
        
        # Persist session
        self._save_session(session)
        
        logger.info(
            f"Ended session {session_id} with {metrics.total_summarizations} "
            f"summarizations"
        )
        
        return session
    
    def get_session_records(self, session_id: str) -> List[SummarizationRecord]:
        """Get all records from a session.
        
        Args:
            session_id: Session ID
        
        Returns:
            List of SummarizationRecords
        """
        session = self.get_session(session_id)
        return session.records if session else []
    
    def get_sessions_by_user(self, user: str) -> List[Session]:
        """Get all sessions for a user.
        
        Args:
            user: User identifier
        
        Returns:
            List of Sessions
        """
        return [s for s in self.sessions.values() if s.user == user]
    
    def list_sessions(self, active_only: bool = False) -> List[Session]:
        """List all sessions.
        
        Args:
            active_only: Only return active sessions
        
        Returns:
            List of Sessions
        """
        sessions = list(self.sessions.values())
        
        if active_only:
            sessions = [s for s in sessions if s.is_active]
        
        return sorted(sessions, key=lambda s: s.created_at, reverse=True)
    
    def _save_session(self, session: Session) -> None:
        """Persist session to disk.
        
        Args:
            session: Session to save
        """
        session_file = self.sessions_dir / f"{session.session_id}.json"
        
        # Prepare data with record details
        session_data = session.to_dict()
        session_data["records"] = [r.to_dict() for r in session.records]
        
        with open(session_file, "w") as f:
            json.dump(session_data, f, indent=2, default=str)
        
        logger.info(f"Saved session {session.session_id} to {session_file}")
    
    def _load_sessions(self) -> None:
        """Load persisted sessions from disk."""
        if not self.sessions_dir.exists():
            return
        
        for session_file in self.sessions_dir.glob("*.json"):
            try:
                with open(session_file, "r") as f:
                    session_data = json.load(f)
                
                # Reconstruct session
                session = Session(
                    session_id=session_data["session_id"],
                    user=session_data.get("user"),
                    model_id=session_data.get("model_id"),
                    metadata=session_data.get("metadata"),
                )
                
                session.created_at = session_data["created_at"]
                session.updated_at = session_data["updated_at"]
                session.ended_at = session_data.get("ended_at")
                session.is_active = session_data.get("is_active", False)
                
                self.sessions[session.session_id] = session
                logger.info(f"Loaded session {session.session_id} from {session_file}")
            
            except Exception as e:
                logger.error(f"Failed to load session from {session_file}: {e}")
    
    def export_session(self, session_id: str) -> Dict[str, Any]:
        """Export a session with all its data.
        
        Args:
            session_id: Session ID
        
        Returns:
            Complete session data
        """
        session = self.get_session(session_id)
        
        if not session:
            logger.error(f"Session {session_id} not found")
            return {}
        
        export_data = session.to_dict()
        export_data["records"] = [r.to_dict() for r in session.records]
        
        # Log to MLflow
        with mlflow.start_run(run_name=f"session_export_{session_id}") as run:
            mlflow.log_dict(export_data, artifact_path="session_export.json")
            mlflow.set_tag("export", "true")
            mlflow.set_tag("session_id", session_id)
        
        logger.info(f"Exported session {session_id}")
        return export_data
