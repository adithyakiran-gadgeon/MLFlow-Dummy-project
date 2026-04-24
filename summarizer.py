"""
Summarizer Module
Core summarization functionality with Groq LLM and MLflow tracking.
Supports iterative refinement of summaries with detailed timing and metrics.
"""

import time
import logging
import json
from typing import Optional, Dict, Any, List
from dataclasses import dataclass, asdict
import mlflow
from langchain_groq import ChatGroq
try:
    from langchain_community.chat_models import ChatOllama
except ImportError:
    ChatOllama = None
from langchain_core.messages import SystemMessage, HumanMessage

from .config import (
    LLM_PROVIDER,
    GROQ_API_KEY,
    GROQ_MODEL,
    OLLAMA_BASE_URL,
    OLLAMA_MODEL,
    DEFAULT_TEMPERATURE,
    DEFAULT_TOP_P,
    DEFAULT_MAX_TOKENS,
    DEFAULT_NUM_ITERATIONS,
    SYSTEM_PROMPTS,
    DEFAULT_STYLE,
    SUMMARY_STYLES,
    MLFLOW_TRACKING_URI,
    ENABLE_PROMPT_VERSIONING,
    ENABLE_SESSIONS,
    SESSION_PERSISTENCE_DIR,
    INITIAL_PROMPTS,
)

logger = logging.getLogger(__name__)


@dataclass
class EventTiming:
    """Tracks timing for a single event."""
    event_name: str
    start_time: float
    end_time: float
    duration_ms: float = None
    
    def __post_init__(self):
        if self.end_time and self.start_time:
            self.duration_ms = (self.end_time - self.start_time) * 1000


@dataclass
class IterationMetrics:
    """Metrics for a single summarization iteration."""
    iteration: int
    summary: str
    input_tokens: int = 0
    output_tokens: int = 0
    total_tokens: int = 0
    duration_ms: float = 0
    prompt_used: str = ""


@dataclass
class SummarizationResult:
    """Complete summarization result with all tracking data."""
    input_text: str
    final_summary: str
    style: str
    system_prompt: str
    model_id: str
    model_parameters: Dict[str, Any]
    num_iterations: int
    iteration_results: List[IterationMetrics]
    total_duration_ms: float
    total_input_tokens: int
    total_output_tokens: int
    total_tokens: int
    event_timings: List[Dict[str, Any]]
    timestamp: str


class Summarizer:
    """Summarizes text using Groq or Ollama LLM with iteration support."""
    
    def __init__(
        self,
        provider: Optional[str] = None,
        model: Optional[str] = None,
        temperature: float = DEFAULT_TEMPERATURE,
        top_p: float = DEFAULT_TOP_P,
        max_tokens: int = DEFAULT_MAX_TOKENS,
        enable_prompt_versioning: bool = ENABLE_PROMPT_VERSIONING,
        enable_sessions: bool = ENABLE_SESSIONS,
    ):
        """Initialize summarizer with specified provider.
        
        Args:
            provider: LLM provider ('groq' or 'ollama')
            model: Model to use (defaults to config)
            temperature: Temperature parameter
            top_p: Top-p parameter
            max_tokens: Maximum tokens in response
            enable_prompt_versioning: Enable prompt versioning support
            enable_sessions: Enable session tracking
        """
        self.provider = provider or LLM_PROVIDER
        self.temperature = temperature
        self.top_p = top_p
        self.max_tokens = max_tokens
        
        if self.provider == "groq":
            if not GROQ_API_KEY or GROQ_API_KEY.startswith("sk-"):
                # Warning: sk- is often OpenAI, but sk-proj- is definitely OpenAI.
                # Groq keys start with gsk_
                if GROQ_API_KEY and GROQ_API_KEY.startswith("sk-"):
                     logger.warning("GROQ_API_KEY looks like an OpenAI key (starts with sk-). Groq keys usually start with gsk_.")
                
            if not GROQ_API_KEY:
                raise ValueError("GROQ_API_KEY not found. Please provide it in .env file.")
            
            self.model_id = model or GROQ_MODEL
            self.llm = ChatGroq(
                api_key=GROQ_API_KEY,
                model_name=self.model_id,
                temperature=temperature,
                max_tokens=max_tokens,
            )
        else:
            self.model_id = model or OLLAMA_MODEL
            if not ChatOllama:
                from langchain_community.llms import Ollama
                self.llm = Ollama(
                    base_url=OLLAMA_BASE_URL,
                    model=self.model_id,
                    temperature=temperature,
                )
            else:
                self.llm = ChatOllama(
                    base_url=OLLAMA_BASE_URL,
                    model=self.model_id,
                    temperature=temperature,
                )
        
        logger.info(f"Summarizer initialized with provider: {self.provider}, model: {self.model_id}")
        
        # Initialize prompt versioning if enabled
        self.enable_prompt_versioning = enable_prompt_versioning
        self.prompt_manager = None
        if self.enable_prompt_versioning:
            try:
                from .prompt_manager import PromptManager
                self.prompt_manager = PromptManager(tracking_uri=MLFLOW_TRACKING_URI)
                self._initialize_prompts()
            except Exception as e:
                logger.warning(f"Could not initialize prompt manager: {e}")
        
        # Initialize session tracking if enabled
        self.enable_sessions = enable_sessions
        self.session_manager = None
        self.current_session_id: Optional[str] = None
        if self.enable_sessions:
            try:
                from .session_manager import SessionManager
                self.session_manager = SessionManager(
                    tracking_uri=MLFLOW_TRACKING_URI,
                    sessions_dir=SESSION_PERSISTENCE_DIR,
                )
            except Exception as e:
                logger.warning(f"Could not initialize session manager: {e}")
        
        # Enable MLflow LangChain autologging for automatic tracing
        try:
            mlflow.langchain.autolog()
        except Exception as e:
            logger.warning(f"Could not enable MLflow autologging: {e}")
    
    def _initialize_prompts(self) -> None:
        """Initialize default prompts in the prompt manager."""
        if not self.prompt_manager:
            return
        
        for prompt_name, prompt_config in INITIAL_PROMPTS.items():
            try:
                existing = self.prompt_manager.get_prompt(prompt_name)
                if not existing:
                    self.prompt_manager.register_prompt(
                        name=prompt_name,
                        template=prompt_config["template"],
                        description=prompt_config.get("description", ""),
                        style=prompt_config.get("style", ""),
                    )
                    logger.info(f"Registered prompt: {prompt_name}")
            except Exception as e:
                logger.warning(f"Could not register prompt {prompt_name}: {e}")
    
    @mlflow.trace
    def summarize(
        self,
        text: str,
        style: str = DEFAULT_STYLE,
        num_iterations: int = DEFAULT_NUM_ITERATIONS,
        system_prompt: Optional[str] = None,
        temperature: Optional[float] = None,
        top_p: Optional[float] = None,
        max_tokens: Optional[int] = None,
    ) -> SummarizationResult:
        """Summarize text with optional iterative refinement.
        
        Args:
            text: Text to summarize
            style: Summarization style ('concise', 'detailed', 'bullet_points', 'executive_summary')
            num_iterations: Number of refinement iterations
            system_prompt: Custom system prompt (defaults to summarizer template)
        
        Returns:
            SummarizationResult with all tracking data
        """
        if not text or len(text.strip()) == 0:
            raise ValueError("Input text cannot be empty")
        
        if style not in SUMMARY_STYLES:
            raise ValueError(f"Invalid style. Choose from: {list(SUMMARY_STYLES.keys())}")
        
        if num_iterations < 1:
            raise ValueError("num_iterations must be at least 1")
        
        overall_start = time.time()
        event_timings = []
        iteration_results = []
        
        # Use provided system prompt or default
        if system_prompt is None:
            system_prompt = SYSTEM_PROMPTS["summarizer"]
        
        # First iteration: Initial summarization
        logger.info(f"Starting summarization with {num_iterations} iteration(s)")
        
        current_text = text
        for iteration in range(1, num_iterations + 1):
            iteration_start = time.time()
            
            # Build prompt based on iteration
            if iteration == 1:
                # First iteration: summarize the original text
                style_instruction = SUMMARY_STYLES.get(style, "")
                prompt = f"{style_instruction}\n\nText to summarize:\n{current_text}"
                prompt_used = "initial_summarization"
            else:
                # Subsequent iterations: refine previous summary
                refiner_prompt = SYSTEM_PROMPTS["refiner"]
                prompt = f"""Original text:
{text}

Current summary:
{current_text}

Please refine this summary to make it better. Keep all critical information but improve clarity and conciseness."""
                system_prompt = refiner_prompt
                prompt_used = f"refinement_iteration_{iteration}"
            # Call LLM
            try:
                llm_start = time.time()
                
                messages = [
                    SystemMessage(content=system_prompt),
                    HumanMessage(content=prompt),
                ]
                
                # Override parameters if provided
                llm_to_use = self.llm
                params = {}
                if temperature is not None: params["temperature"] = temperature
                if top_p is not None: params["top_p"] = top_p
                if max_tokens is not None: params["max_tokens"] = max_tokens
                
                if params:
                    if hasattr(self.llm, "bind"):
                        llm_to_use = self.llm.bind(**params)
                    else:
                        # Fallback for older LLM types if bind is not available
                        for k, v in params.items():
                            if hasattr(llm_to_use, k):
                                setattr(llm_to_use, k, v)
                
                response = llm_to_use.invoke(messages)
                
                llm_end = time.time()
                summary_text = response.content
                
                # Extract token counts from response metadata if available
                input_tokens = 0
                output_tokens = 0
                total_tokens = 0
                
                # Try to get token usage from response (handles Groq and Ollama variations)
                if hasattr(response, 'response_metadata'):
                    meta = response.response_metadata
                    usage = meta.get('token_usage') or meta.get('usage') or {}
                    
                    input_tokens = usage.get('prompt_tokens') or usage.get('input_tokens') or 0
                    output_tokens = usage.get('completion_tokens') or usage.get('output_tokens') or 0
                    total_tokens = usage.get('total_tokens') or (input_tokens + output_tokens)
                
                iteration_end = time.time()
                
                # Record iteration metrics
                iteration_metric = IterationMetrics(
                    iteration=iteration,
                    summary=summary_text,
                    input_tokens=input_tokens,
                    output_tokens=output_tokens,
                    total_tokens=total_tokens,
                    duration_ms=(iteration_end - iteration_start) * 1000,
                    prompt_used=prompt_used,
                )
                iteration_results.append(iteration_metric)
                
                # Record timing event
                event_timings.append({
                    "event": f"iteration_{iteration}_llm_call",
                    "start_time": llm_start,
                    "end_time": llm_end,
                    "duration_ms": (llm_end - llm_start) * 1000,
                })
                
                current_text = summary_text
                logger.info(f"Iteration {iteration} completed in {(iteration_end - iteration_start) * 1000:.2f}ms")
                
            except Exception as e:
                logger.error(f"Error during iteration {iteration}: {str(e)}")
                raise
        
        overall_end = time.time()
        total_duration = overall_end - overall_start
        
        # Aggregate token counts
        total_input_tokens = sum(r.input_tokens for r in iteration_results)
        total_output_tokens = sum(r.output_tokens for r in iteration_results)
        total_tokens = sum(r.total_tokens for r in iteration_results)
        
        # Create result object
        result = SummarizationResult(
            input_text=text,
            final_summary=current_text,
            style=style,
            system_prompt=system_prompt,
            model_id=self.model_id,
            model_parameters={
                "temperature": temperature if temperature is not None else self.temperature,
                "top_p": top_p if top_p is not None else self.top_p,
                "max_tokens": max_tokens if max_tokens is not None else self.max_tokens,
            },
            num_iterations=num_iterations,
            iteration_results=iteration_results,
            total_duration_ms=total_duration * 1000,
            total_input_tokens=total_input_tokens,
            total_output_tokens=total_output_tokens,
            total_tokens=total_tokens,
            event_timings=event_timings,
            timestamp=time.strftime("%Y-%m-%d %H:%M:%S"),
        )
        
        logger.info(f"Summarization completed in {total_duration:.2f}s with {num_iterations} iteration(s)")
        logger.info(f"Total tokens used: {total_tokens} (input: {total_input_tokens}, output: {total_output_tokens})")
        
        return result
    
    def create_session(
        self,
        user: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> Optional[str]:
        """Create a new session for tracking summarizations.
        
        Args:
            user: User identifier
            metadata: Additional metadata
        
        Returns:
            Session ID or None if sessions not enabled
        """
        if not self.session_manager:
            return None
        
        session = self.session_manager.create_session(
            user=user,
            model_id=self.model_id,
            metadata=metadata,
        )
        
        self.current_session_id = session.session_id
        return session.session_id
    
    def end_current_session(self) -> Optional[Dict[str, Any]]:
        """End the current session.
        
        Returns:
            Session summary or None
        """
        if not self.session_manager or not self.current_session_id:
            return None
        
        session = self.session_manager.end_session(self.current_session_id)
        self.current_session_id = None
        
        return session.to_dict() if session else None
    
    def record_to_session(
        self,
        result: SummarizationResult,
        prompt_name: str = "summarizer",
        prompt_version: int = 1,
    ) -> Optional[str]:
        """Record a summarization to the current session.
        
        Args:
            result: SummarizationResult
            prompt_name: Name of prompt used
            prompt_version: Version of prompt used
        
        Returns:
            Record ID or None
        """
        if not self.session_manager or not self.current_session_id:
            return None
        
        record = self.session_manager.record_summarization(
            session_id=self.current_session_id,
            text=result.input_text,
            summary=result.final_summary,
            style=result.style,
            prompt_name=prompt_name,
            prompt_version=prompt_version,
            input_tokens=result.total_input_tokens,
            output_tokens=result.total_output_tokens,
            duration_ms=result.total_duration_ms,
            model_id=result.model_id,
        )
        
        return record.id if record else None
    
    def log_to_mlflow(self, result: SummarizationResult, run_name: Optional[str] = None):
        """Log summarization result to MLflow.
        
        Args:
            result: SummarizationResult object
            run_name: Optional run name
        """
        with mlflow.start_run(run_name=run_name or "summarization"):
            # Log parameters
            mlflow.log_param("model_id", result.model_id)
            mlflow.log_param("style", result.style)
            mlflow.log_param("num_iterations", result.num_iterations)
            mlflow.log_param("temperature", result.model_parameters["temperature"])
            mlflow.log_param("top_p", result.model_parameters["top_p"])
            mlflow.log_param("max_tokens", result.model_parameters["max_tokens"])
            
            # Log metrics
            mlflow.log_metric("total_duration_ms", result.total_duration_ms)
            mlflow.log_metric("total_input_tokens", result.total_input_tokens)
            mlflow.log_metric("total_output_tokens", result.total_output_tokens)
            mlflow.log_metric("total_tokens", result.total_tokens)
            mlflow.log_metric("input_length_chars", len(result.input_text))
            mlflow.log_metric("output_length_chars", len(result.final_summary))
            mlflow.log_metric("compression_ratio", len(result.input_text) / len(result.final_summary))
            
            # Log per-iteration metrics
            for iter_result in result.iteration_results:
                mlflow.log_metric(f"iteration_{iter_result.iteration}_duration_ms", iter_result.duration_ms)
                mlflow.log_metric(f"iteration_{iter_result.iteration}_input_tokens", iter_result.input_tokens)
                mlflow.log_metric(f"iteration_{iter_result.iteration}_output_tokens", iter_result.output_tokens)
            
            # Log event timings
            for event in result.event_timings:
                mlflow.log_metric(f"event_{event['event']}_duration_ms", event['duration_ms'])
            
            # Log artifacts
            # Full result as JSON
            result_dict = asdict(result)
            result_dict["iteration_results"] = [asdict(r) for r in result.iteration_results]
            mlflow.log_dict(result_dict, "summarization_result.json")
            
            # Input text
            mlflow.log_text(result.input_text, "input_text.txt")
            
            # Final summary
            mlflow.log_text(result.final_summary, "final_summary.txt")
            
            # System prompt
            mlflow.log_text(result.system_prompt, "system_prompt.txt")
            
            # All iteration summaries
            iterations_text = "\n\n".join([
                f"=== Iteration {r.iteration} ===\n{r.summary}"
                for r in result.iteration_results
            ])
            mlflow.log_text(iterations_text, "all_iterations.txt")
            
            logger.info(f"Summarization results logged to MLflow run")
    
    @staticmethod
    def result_to_json(result: SummarizationResult) -> str:
        """Convert result to JSON string.
        
        Args:
            result: SummarizationResult object
        
        Returns:
            JSON string representation
        """
        result_dict = asdict(result)
        result_dict["iteration_results"] = [asdict(r) for r in result.iteration_results]
        return json.dumps(result_dict, indent=2)
