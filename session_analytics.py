"""
Session Analytics and Visualization
Provides analytics, insights, and visualization for sessions and prompts.
"""

import logging
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from pathlib import Path
import json

from .session_manager import Session, SummarizationRecord, SessionManager
from .prompt_manager import PromptManager, PromptVersion

logger = logging.getLogger(__name__)


class SessionAnalytics:
    """Analytics for sessions and summarizations."""
    
    @staticmethod
    def get_user_statistics(sessions: List[Session]) -> Dict[str, Any]:
        """Get statistics for a group of sessions.
        
        Args:
            sessions: List of Session objects
        
        Returns:
            Dictionary of analytics
        """
        if not sessions:
            return {}
        
        total_duration_ms = sum(s.metrics.total_duration_ms for s in sessions)
        total_summarizations = sum(s.metrics.total_summarizations for s in sessions)
        total_input_tokens = sum(s.metrics.total_input_tokens for s in sessions)
        total_output_tokens = sum(s.metrics.total_output_tokens for s in sessions)
        
        styles_stats = {}
        for session in sessions:
            for style, count in session.metrics.summarizations_by_style.items():
                if style not in styles_stats:
                    styles_stats[style] = 0
                styles_stats[style] += count
        
        return {
            "session_count": len(sessions),
            "total_summarizations": total_summarizations,
            "total_input_tokens": total_input_tokens,
            "total_output_tokens": total_output_tokens,
            "total_duration_ms": total_duration_ms,
            "average_duration_ms": (
                total_duration_ms / total_summarizations if total_summarizations > 0 else 0
            ),
            "summarizations_by_style": styles_stats,
            "average_summarizations_per_session": (
                total_summarizations / len(sessions) if sessions else 0
            ),
        }
    
    @staticmethod
    def compare_sessions(session1: Session, session2: Session) -> Dict[str, Any]:
        """Compare two sessions.
        
        Args:
            session1: First session
            session2: Second session
        
        Returns:
            Comparison dictionary
        """
        metrics1 = session1.metrics
        metrics2 = session2.metrics
        
        return {
            "session1_id": session1.session_id,
            "session2_id": session2.session_id,
            "summarizations_diff": metrics2.total_summarizations - metrics1.total_summarizations,
            "input_tokens_diff": metrics2.total_input_tokens - metrics1.total_input_tokens,
            "output_tokens_diff": metrics2.total_output_tokens - metrics1.total_output_tokens,
            "duration_ms_diff": metrics2.total_duration_ms - metrics1.total_duration_ms,
            "average_duration_ms_diff": (
                metrics2.average_duration_ms - metrics1.average_duration_ms
            ),
            "efficiency_ratio1": (
                metrics1.total_output_tokens / metrics1.total_input_tokens
                if metrics1.total_input_tokens > 0
                else 0
            ),
            "efficiency_ratio2": (
                metrics2.total_output_tokens / metrics2.total_input_tokens
                if metrics2.total_input_tokens > 0
                else 0
            ),
        }
    
    @staticmethod
    def get_style_performance(sessions: List[Session]) -> Dict[str, Dict[str, Any]]:
        """Analyze performance by summarization style.
        
        Args:
            sessions: List of Session objects
        
        Returns:
            Dictionary of performance stats by style
        """
        style_stats: Dict[str, Dict[str, Any]] = {}
        
        for session in sessions:
            for record in session.records:
                style = record.style
                
                if style not in style_stats:
                    style_stats[style] = {
                        "count": 0,
                        "total_duration_ms": 0,
                        "total_input_tokens": 0,
                        "total_output_tokens": 0,
                        "average_duration_ms": 0,
                    }
                
                stats = style_stats[style]
                stats["count"] += 1
                stats["total_duration_ms"] += record.duration_ms
                stats["total_input_tokens"] += record.input_tokens
                stats["total_output_tokens"] += record.output_tokens
        
        # Calculate averages
        for style, stats in style_stats.items():
            if stats["count"] > 0:
                stats["average_duration_ms"] = stats["total_duration_ms"] / stats["count"]
            stats["efficiency_ratio"] = (
                stats["total_output_tokens"] / stats["total_input_tokens"]
                if stats["total_input_tokens"] > 0
                else 0
            )
        
        return style_stats
    
    @staticmethod
    def get_prompt_usage_stats(
        sessions: List[Session], prompt_manager: Optional[PromptManager] = None
    ) -> Dict[str, Dict[str, Any]]:
        """Get usage statistics for prompts.
        
        Args:
            sessions: List of Session objects
            prompt_manager: PromptManager instance (optional)
        
        Returns:
            Dictionary of prompt usage stats
        """
        prompt_stats: Dict[str, Dict[str, Any]] = {}
        
        for session in sessions:
            for record in session.records:
                key = f"{record.prompt_name}_v{record.prompt_version}"
                
                if key not in prompt_stats:
                    prompt_stats[key] = {
                        "prompt_name": record.prompt_name,
                        "version": record.prompt_version,
                        "usage_count": 0,
                        "total_duration_ms": 0,
                        "total_input_tokens": 0,
                        "total_output_tokens": 0,
                        "average_duration_ms": 0,
                        "styles_used": {},
                    }
                
                stats = prompt_stats[key]
                stats["usage_count"] += 1
                stats["total_duration_ms"] += record.duration_ms
                stats["total_input_tokens"] += record.input_tokens
                stats["total_output_tokens"] += record.output_tokens
                
                style = record.style
                stats["styles_used"][style] = stats["styles_used"].get(style, 0) + 1
        
        # Calculate averages
        for key, stats in prompt_stats.items():
            if stats["usage_count"] > 0:
                stats["average_duration_ms"] = stats["total_duration_ms"] / stats["usage_count"]
            stats["efficiency_ratio"] = (
                stats["total_output_tokens"] / stats["total_input_tokens"]
                if stats["total_input_tokens"] > 0
                else 0
            )
        
        return prompt_stats


class AnalyticsExporter:
    """Export analytics in various formats."""
    
    @staticmethod
    def export_to_json(analytics: Dict[str, Any], filepath: Path) -> None:
        """Export analytics to JSON.
        
        Args:
            analytics: Analytics dictionary
            filepath: Output file path
        """
        with open(filepath, "w") as f:
            json.dump(analytics, f, indent=2, default=str)
        
        logger.info(f"Exported analytics to {filepath}")
    
    @staticmethod
    def export_to_csv_sessions(sessions: List[Session], filepath: Path) -> None:
        """Export session data to CSV.
        
        Args:
            sessions: List of sessions
            filepath: Output file path
        """
        try:
            import csv
            
            with open(filepath, "w", newline="") as f:
                if not sessions:
                    return
                
                fieldnames = [
                    "session_id",
                    "user",
                    "model_id",
                    "created_at",
                    "ended_at",
                    "duration_seconds",
                    "total_summarizations",
                    "total_input_tokens",
                    "total_output_tokens",
                    "total_duration_ms",
                    "average_duration_ms",
                ]
                
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                
                for session in sessions:
                    metrics = session.metrics
                    writer.writerow({
                        "session_id": session.session_id,
                        "user": session.user,
                        "model_id": session.model_id,
                        "created_at": session.created_at,
                        "ended_at": session.ended_at,
                        "duration_seconds": session.get_duration().total_seconds(),
                        "total_summarizations": metrics.total_summarizations,
                        "total_input_tokens": metrics.total_input_tokens,
                        "total_output_tokens": metrics.total_output_tokens,
                        "total_duration_ms": metrics.total_duration_ms,
                        "average_duration_ms": metrics.average_duration_ms,
                    })
            
            logger.info(f"Exported {len(sessions)} sessions to {filepath}")
        
        except ImportError:
            logger.error("csv module not available")
    
    @staticmethod
    def export_to_csv_records(records: List[SummarizationRecord], filepath: Path) -> None:
        """Export summarization records to CSV.
        
        Args:
            records: List of summarization records
            filepath: Output file path
        """
        try:
            import csv
            
            with open(filepath, "w", newline="") as f:
                if not records:
                    return
                
                fieldnames = [
                    "record_id",
                    "timestamp",
                    "style",
                    "prompt_name",
                    "prompt_version",
                    "input_tokens",
                    "output_tokens",
                    "duration_ms",
                    "model_id",
                    "text_length",
                    "summary_length",
                ]
                
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                
                for record in records:
                    writer.writerow({
                        "record_id": record.id,
                        "timestamp": record.timestamp,
                        "style": record.style,
                        "prompt_name": record.prompt_name,
                        "prompt_version": record.prompt_version,
                        "input_tokens": record.input_tokens,
                        "output_tokens": record.output_tokens,
                        "duration_ms": record.duration_ms,
                        "model_id": record.model_id,
                        "text_length": len(record.text),
                        "summary_length": len(record.summary),
                    })
            
            logger.info(f"Exported {len(records)} records to {filepath}")
        
        except ImportError:
            logger.error("csv module not available")
    
    @staticmethod
    def generate_report(
        session_manager: SessionManager,
        prompt_manager: PromptManager,
        output_dir: Path,
    ) -> Dict[str, str]:
        """Generate comprehensive analytics report.
        
        Args:
            session_manager: SessionManager instance
            prompt_manager: PromptManager instance
            output_dir: Output directory for report files
        
        Returns:
            Dictionary of generated report files
        """
        output_dir.mkdir(parents=True, exist_ok=True)
        
        sessions = session_manager.list_sessions()
        all_records = [r for s in sessions for r in s.records]
        
        report_files = {}
        
        # Session statistics
        session_stats = SessionAnalytics.get_user_statistics(sessions)
        session_stats_file = output_dir / "session_statistics.json"
        AnalyticsExporter.export_to_json(session_stats, session_stats_file)
        report_files["session_statistics"] = str(session_stats_file)
        
        # Style performance
        style_performance = SessionAnalytics.get_style_performance(sessions)
        style_performance_file = output_dir / "style_performance.json"
        AnalyticsExporter.export_to_json(style_performance, style_performance_file)
        report_files["style_performance"] = str(style_performance_file)
        
        # Prompt usage
        prompt_usage = SessionAnalytics.get_prompt_usage_stats(sessions, prompt_manager)
        prompt_usage_file = output_dir / "prompt_usage_statistics.json"
        AnalyticsExporter.export_to_json(prompt_usage, prompt_usage_file)
        report_files["prompt_usage"] = str(prompt_usage_file)
        
        # Session CSV export
        sessions_csv_file = output_dir / "sessions.csv"
        AnalyticsExporter.export_to_csv_sessions(sessions, sessions_csv_file)
        report_files["sessions_csv"] = str(sessions_csv_file)
        
        # Records CSV export
        records_csv_file = output_dir / "summarization_records.csv"
        AnalyticsExporter.export_to_csv_records(all_records, records_csv_file)
        report_files["records_csv"] = str(records_csv_file)
        
        # Prompt registry
        prompt_registry = prompt_manager.export_prompt_registry()
        prompt_registry_file = output_dir / "prompt_registry.json"
        AnalyticsExporter.export_to_json(prompt_registry, prompt_registry_file)
        report_files["prompt_registry"] = str(prompt_registry_file)
        
        logger.info(f"Generated analytics report in {output_dir}")
        
        return report_files
