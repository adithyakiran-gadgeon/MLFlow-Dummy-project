"""
Prompt Version Manager
Manages prompt versioning using MLflow's prompt registry capabilities.
Enables tracking, versioning, and comparison of summarization prompts.
"""

import json
import logging
from typing import Optional, List, Dict, Any
from datetime import datetime
import mlflow
from mlflow.entities.prompt import PromptData

logger = logging.getLogger(__name__)


class PromptVersion:
    """Represents a single version of a prompt."""
    
    def __init__(
        self,
        name: str,
        template: str,
        version: int,
        description: str = "",
        style: str = "",
        metadata: Optional[Dict[str, Any]] = None,
    ):
        self.name = name
        self.template = template
        self.version = version
        self.description = description
        self.style = style
        self.metadata = metadata or {}
        self.created_at = datetime.utcnow().isoformat()
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary representation."""
        return {
            "name": self.name,
            "template": self.template,
            "version": self.version,
            "description": self.description,
            "style": self.style,
            "metadata": self.metadata,
            "created_at": self.created_at,
        }


class PromptManager:
    """Manages prompt versioning and registry using MLflow."""
    
    def __init__(self, tracking_uri: str = "http://localhost:5000"):
        """Initialize prompt manager.
        
        Args:
            tracking_uri: MLflow tracking server URI
        """
        mlflow.set_tracking_uri(tracking_uri)
        self.tracking_uri = tracking_uri
        self.prompt_versions: Dict[str, List[PromptVersion]] = {}
        logger.info(f"PromptManager initialized with tracking URI: {tracking_uri}")
    
    def register_prompt(
        self,
        name: str,
        template: str,
        description: str = "",
        style: str = "",
        metadata: Optional[Dict[str, Any]] = None,
    ) -> PromptVersion:
        """Register a new prompt version.
        
        Args:
            name: Unique prompt name (e.g., "summarizer", "refiner")
            template: Prompt template string
            description: Human-readable description
            style: Associated summarization style
            metadata: Additional metadata
        
        Returns:
            PromptVersion object
        """
        # Get next version number
        version = len(self.prompt_versions.get(name, [])) + 1
        
        prompt = PromptVersion(
            name=name,
            template=template,
            version=version,
            description=description,
            style=style,
            metadata=metadata,
        )
        
        # Store in registry
        if name not in self.prompt_versions:
            self.prompt_versions[name] = []
        
        self.prompt_versions[name].append(prompt)
        
        # Log to MLflow
        with mlflow.start_run(run_name=f"prompt_registration_{name}_v{version}") as run:
            mlflow.log_param("prompt_name", name)
            mlflow.log_param("prompt_version", version)
            mlflow.log_param("prompt_style", style)
            mlflow.log_text(template, artifact_path="prompt_template.txt")
            mlflow.log_dict(prompt.to_dict(), artifact_path="prompt_metadata.json")
            
            mlflow.set_tag("prompt_registry", "true")
            mlflow.set_tag("prompt_name", name)
            mlflow.set_tag("version", version)
        
        logger.info(f"Registered prompt '{name}' version {version}")
        return prompt
    
    def get_prompt(self, name: str, version: Optional[int] = None) -> Optional[PromptVersion]:
        """Retrieve a specific prompt version.
        
        Args:
            name: Prompt name
            version: Specific version (defaults to latest)
        
        Returns:
            PromptVersion or None if not found
        """
        if name not in self.prompt_versions:
            logger.warning(f"Prompt '{name}' not found in registry")
            return None
        
        versions = self.prompt_versions[name]
        
        if not versions:
            return None
        
        if version is None:
            # Return latest version
            return versions[-1]
        
        # Find specific version
        for prompt in versions:
            if prompt.version == version:
                return prompt
        
        logger.warning(f"Prompt '{name}' version {version} not found")
        return None
    
    def get_all_versions(self, name: str) -> List[PromptVersion]:
        """Get all versions of a prompt.
        
        Args:
            name: Prompt name
        
        Returns:
            List of PromptVersion objects
        """
        return self.prompt_versions.get(name, [])
    
    def update_prompt(
        self,
        name: str,
        template: str,
        description: str = "",
        metadata: Optional[Dict[str, Any]] = None,
    ) -> PromptVersion:
        """Create a new version of an existing prompt.
        
        Args:
            name: Prompt name
            template: Updated template
            description: Description of changes
            metadata: Additional metadata
        
        Returns:
            New PromptVersion
        """
        existing_versions = self.prompt_versions.get(name, [])
        
        # Get style from previous version
        style = existing_versions[-1].style if existing_versions else ""
        
        # Register as new version
        new_prompt = self.register_prompt(
            name=name,
            template=template,
            description=description,
            style=style,
            metadata=metadata,
        )
        
        logger.info(f"Updated prompt '{name}' to version {new_prompt.version}")
        return new_prompt
    
    def compare_versions(self, name: str, version1: int, version2: int) -> Dict[str, Any]:
        """Compare two versions of a prompt.
        
        Args:
            name: Prompt name
            version1: First version number
            version2: Second version number
        
        Returns:
            Comparison dictionary
        """
        prompt1 = self.get_prompt(name, version1)
        prompt2 = self.get_prompt(name, version2)
        
        if not prompt1 or not prompt2:
            logger.error(f"Could not find versions {version1} or {version2} of prompt '{name}'")
            return {}
        
        # Log comparison to MLflow
        with mlflow.start_run(run_name=f"prompt_comparison_{name}_v{version1}_vs_v{version2}") as run:
            comparison = {
                "name": name,
                "version1": version1,
                "version2": version2,
                "template1": prompt1.template,
                "template2": prompt2.template,
                "description1": prompt1.description,
                "description2": prompt2.description,
                "created_at1": prompt1.created_at,
                "created_at2": prompt2.created_at,
                "template_length1": len(prompt1.template),
                "template_length2": len(prompt2.template),
                "template_change": len(prompt2.template) - len(prompt1.template),
            }
            
            mlflow.log_dict(comparison, artifact_path="comparison.json")
            mlflow.log_text(prompt1.template, artifact_path="template_v1.txt")
            mlflow.log_text(prompt2.template, artifact_path="template_v2.txt")
            
            mlflow.set_tag("comparison", "true")
            mlflow.set_tag("prompt_name", name)
        
        logger.info(f"Compared versions {version1} and {version2} of prompt '{name}'")
        return comparison
    
    def get_prompt_history(self, name: str) -> List[Dict[str, Any]]:
        """Get version history for a prompt.
        
        Args:
            name: Prompt name
        
        Returns:
            List of prompt version dictionaries
        """
        versions = self.get_all_versions(name)
        return [v.to_dict() for v in versions]
    
    def list_prompts(self) -> List[str]:
        """List all registered prompt names.
        
        Returns:
            List of prompt names
        """
        return list(self.prompt_versions.keys())
    
    def export_prompt_registry(self) -> Dict[str, Any]:
        """Export entire prompt registry.
        
        Returns:
            Dictionary of all prompts and versions
        """
        registry = {}
        for name, versions in self.prompt_versions.items():
            registry[name] = [v.to_dict() for v in versions]
        
        # Log to MLflow
        with mlflow.start_run(run_name="prompt_registry_export") as run:
            mlflow.log_dict(registry, artifact_path="prompt_registry.json")
            mlflow.set_tag("export", "true")
        
        logger.info("Exported prompt registry")
        return registry
    
    def use_prompt(self, name: str, version: Optional[int] = None, **kwargs) -> Optional[str]:
        """Get a prompt template for use, with optional variable substitution.
        
        Args:
            name: Prompt name
            version: Specific version (defaults to latest)
            **kwargs: Variables to substitute in template
        
        Returns:
            Formatted prompt template or None if not found
        """
        prompt = self.get_prompt(name, version)
        
        if not prompt:
            return None
        
        template = prompt.template
        
        # Simple variable substitution: {variable_name} -> value
        try:
            return template.format(**kwargs)
        except KeyError as e:
            logger.error(f"Missing variable in prompt template: {e}")
            return template
