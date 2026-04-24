# MLflow Prompt Versioning & Session Features

## Overview

This document describes the new MLflow prompt versioning and session management features added to the GenAI Research Assistant project.

## Features Added

### 1. Prompt Versioning (`prompt_manager.py`)

The `PromptManager` class provides comprehensive prompt management capabilities:

#### Key Features:
- **Version Control**: Track multiple versions of prompts with version history
- **Registry**: Central registry of all prompts used in the system
- **Comparison**: Compare different versions of prompts to track changes
- **MLflow Integration**: All prompt operations are logged to MLflow for traceability

#### Main Classes:
- `PromptVersion`: Represents a single prompt version with metadata
- `PromptManager`: Manages prompt lifecycle and versioning

#### Usage:

```python
from genai_research_assistant.prompt_manager import PromptManager

# Initialize
pm = PromptManager(tracking_uri="http://localhost:5000")

# Register a prompt
prompt = pm.register_prompt(
    name="summarizer_concise",
    template="Your prompt template here with {variable}",
    description="Concise summarization prompt",
    style="concise",
    metadata={"author": "team", "tested": True}
)

# Get latest version
latest = pm.get_prompt("summarizer_concise")

# Get specific version
v2 = pm.get_prompt("summarizer_concise", version=2)

# Create new version
new_prompt = pm.update_prompt(
    name="summarizer_concise",
    template="Updated template",
    description="Updated with improvements"
)

# Compare versions
comparison = pm.compare_versions("summarizer_concise", 1, 2)

# Get version history
history = pm.get_prompt_history("summarizer_concise")

# Export entire registry
registry = pm.export_prompt_registry()
```

#### Pre-configured Prompts:

The system comes with pre-configured prompts for different summarization styles:
- `summarizer_concise`: 1-2 sentence concise summaries
- `summarizer_detailed`: Detailed summaries with key points
- `summarizer_bullet_points`: Bullet point format summaries
- `summarizer_executive`: Executive summary format
- `refiner`: Refinement and improvement prompt

All prompts are automatically registered on first use.

### 2. Session Management (`session_manager.py`)

The `SessionManager` class enables multi-turn conversation-like interactions with coherent tracking:

#### Key Features:
- **Session Lifecycle**: Create, track, and end sessions
- **Record Tracking**: Each summarization is recorded with full metadata
- **Persistence**: Sessions are automatically persisted to disk
- **User Tracking**: Track sessions by user for analytics
- **MLflow Integration**: All session events logged to MLflow

#### Main Classes:
- `Session`: Represents a summarization session
- `SummarizationRecord`: Individual summarization records within a session
- `SessionMetrics`: Aggregated metrics for a session
- `SessionManager`: Manages session lifecycle

#### Usage:

```python
from genai_research_assistant.session_manager import SessionManager

# Initialize
sm = SessionManager(
    tracking_uri="http://localhost:5000",
    sessions_dir=Path("./sessions")
)

# Create session
session = sm.create_session(
    user="user@example.com",
    model_id="mixtral-8x7b-32768",
    metadata={"project": "research", "version": "1.0"}
)
session_id = session.session_id

# Record summarizations
record = sm.record_summarization(
    session_id=session_id,
    text="Input text...",
    summary="Summary...",
    style="concise",
    prompt_name="summarizer_concise",
    prompt_version=1,
    input_tokens=100,
    output_tokens=50,
    duration_ms=1234.5,
    model_id="mixtral-8x7b-32768"
)

# Get session
session = sm.get_session(session_id)
metrics = session.metrics

# List sessions
all_sessions = sm.list_sessions()
active_sessions = sm.list_sessions(active_only=True)
user_sessions = sm.get_sessions_by_user("user@example.com")

# Get session records
records = sm.get_session_records(session_id)

# End session
ended_session = sm.end_session(session_id)

# Export session
export_data = sm.export_session(session_id)
```

#### Session Persistence:

Sessions are automatically persisted to:
- Default: `~/.mlflow_sessions/`
- Configured by: `SESSION_PERSISTENCE_DIR` in config.py

Each session is stored as a JSON file with the session ID as filename.

### 3. Session Analytics (`session_analytics.py`)

The `SessionAnalytics` class provides analysis and insights:

#### Key Features:
- **Statistical Analysis**: Compute aggregated statistics across sessions
- **Performance Analysis**: Analyze performance by summarization style
- **Prompt Usage**: Track and analyze prompt usage patterns
- **Comparisons**: Compare sessions or styles
- **Export**: Export analytics in JSON and CSV formats

#### Main Classes:
- `SessionAnalytics`: Static methods for analytics computations
- `AnalyticsExporter`: Export analytics in various formats

#### Usage:

```python
from genai_research_assistant.session_analytics import SessionAnalytics, AnalyticsExporter
from pathlib import Path

# Get overall statistics
sessions = sm.list_sessions()
stats = SessionAnalytics.get_user_statistics(sessions)
# Returns: session_count, total_summarizations, tokens, duration, performance metrics

# Get performance by style
style_performance = SessionAnalytics.get_style_performance(sessions)
# For each style: count, total_duration, tokens, efficiency_ratio

# Get prompt usage statistics
prompt_usage = SessionAnalytics.get_prompt_usage_stats(sessions, pm)
# For each prompt version: usage_count, duration, tokens, styles_used

# Compare two sessions
comparison = SessionAnalytics.compare_sessions(session1, session2)

# Export analytics
export_dir = Path("./analytics_reports")
AnalyticsExporter.export_to_json(stats, export_dir / "stats.json")
AnalyticsExporter.export_to_csv_sessions(sessions, export_dir / "sessions.csv")
AnalyticsExporter.export_to_csv_records(records, export_dir / "records.csv")

# Generate comprehensive report
report_files = AnalyticsExporter.generate_report(sm, pm, export_dir)
# Generates: session_statistics.json, style_performance.json, prompt_usage_statistics.json,
# sessions.csv, summarization_records.csv, prompt_registry.json
```

### 4. Summarizer Integration

The `Summarizer` class now includes prompt versioning and session management capabilities:

#### New Constructor Parameters:
```python
summarizer = Summarizer(
    enable_prompt_versioning=True,  # Enable/disable prompt versioning
    enable_sessions=True,            # Enable/disable session tracking
)
```

#### New Methods:
```python
# Session management
session_id = summarizer.create_session(user="user@example.com", metadata={})
session_summary = summarizer.end_current_session()
record_id = summarizer.record_to_session(result, prompt_name="summarizer", prompt_version=1)

# Prompt access
if summarizer.prompt_manager:
    prompt = summarizer.prompt_manager.get_prompt("summarizer_concise")
```

### 5. Configuration (`config.py`)

New configuration options added:

```python
# Prompt Versioning
ENABLE_PROMPT_VERSIONING = True                    # Enable/disable feature
PROMPT_REGISTRY_AUTO_SAVE = True                   # Auto-save registry to disk
SESSION_TIMEOUT_HOURS = 24                         # Session timeout
MAX_INACTIVE_SESSIONS = 100                        # Max inactive sessions to keep

# Session Management
ENABLE_SESSIONS = True                             # Enable/disable feature
SESSIONS_AUTO_SAVE = True                          # Auto-save sessions
SESSION_PERSISTENCE_DIR = PROJECT_ROOT / "sessions"
SESSION_EXPORT_FORMAT = "json"                     # Export format

# Session Analytics
ENABLE_SESSION_ANALYTICS = True                    # Enable/disable feature
SESSION_ANALYTICS_EXPORT_INTERVAL = 60             # Export interval in seconds

# Initial Prompts
INITIAL_PROMPTS = {
    "summarizer_concise": {...},
    "summarizer_detailed": {...},
    # ... more prompts
}
```

### 6. Streamlit UI Integration (`app.py`)

#### New UI Sections:

**Session Management Sidebar:**
- New Session button: Create new session with optional user ID
- End Session button: End current session
- Current session indicator: Shows active session ID

**Prompt Versioning Sidebar:**
- Prompt selector: Choose from registered prompts
- Version selector: Select specific prompt version
- Profile tracking: Prompts used for summarization

**Session Analytics Tab:**
- Overall statistics (active sessions, total summarizations, tokens)
- Performance by style (count, duration, efficiency)
- Session history table
- Full report generator button

**Prompt Management Tab:**
- Available prompts list with versions
- Version comparison tool
- Prompt registry export

#### Usage in UI:

1. **Create Session:**
   - Click "🆕 New Session" button in sidebar
   - Optionally enter user ID
   - Confirm to create

2. **Use Prompts:**
   - Select prompt from dropdown
   - Select version to use
   - Perform summarization
   - Automatically recorded with prompt metadata

3. **View Analytics:**
   - Go to "📈 Session Analytics" tab
   - Review performance metrics
   - Compare styles and prompts
   - Export full report

4. **Manage Prompts:**
   - Go to "🎯 Prompts" tab
   - View all registered prompts
   - Compare versions
   - Export registry

## Environment Configuration

Add these to your `.env` file:

```
# Prompt Versioning
ENABLE_PROMPT_VERSIONING=true
PROMPT_REGISTRY_AUTO_SAVE=true

# Session Management
ENABLE_SESSIONS=true
SESSIONS_AUTO_SAVE=true
SESSION_TIMEOUT_HOURS=24
MAX_INACTIVE_SESSIONS=100
SESSION_EXPORT_FORMAT=json

# Session Analytics
ENABLE_SESSION_ANALYTICS=true
SESSION_ANALYTICS_EXPORT_INTERVAL=60
```

## MLflow Integration

All operations are automatically logged to MLflow:

### Logged Information:
- **Prompts:** Registration, versioning, comparisons
- **Sessions:** Creation, termination, events
- **Summarizations:** Each summary with session and prompt metadata
- **Analytics:** Reports and exports

### View in MLflow:
1. Start MLflow UI: `mlflow ui`
2. Navigate to experiment
3. View runs with tags:
   - `session=true`: Session events
   - `prompt_registry=true`: Prompt operations
   - `comparison=true`: Version comparisons

## Data Persistence

### Session Files:
- Location: `~/.mlflow_sessions/` (or configured `SESSION_PERSISTENCE_DIR`)
- Format: `{session_id}.json`
- Contains: All session metadata and records

### Analytics Exports:
- Format options: JSON, CSV
- Location: Configured output directory
- Files:
  - `session_statistics.json`
  - `style_performance.json`
  - `prompt_usage_statistics.json`
  - `sessions.csv`
  - `summarization_records.csv`
  - `prompt_registry.json`

## Best Practices

1. **Session Management:**
   - Create new session per user/task
   - End sessions when done
   - Use meaningful user IDs for tracking

2. **Prompt Versioning:**
   - Version prompts when making improvements
   - Add clear descriptions for versions
   - Compare versions before deploying

3. **Analytics:**
   - Export reports regularly
   - Review performance trends
   - Use insights to optimize prompts

4. **MLflow Tracking:**
   - Check MLflow dashboard for full history
   - Use tags and artifacts for organization
   - Export data for further analysis

## Troubleshooting

### Sessions not persisting:
- Check `SESSION_PERSISTENCE_DIR` is writable
- Verify `SESSIONS_AUTO_SAVE=true`

### Prompts not registering:
- Check `ENABLE_PROMPT_VERSIONING=true`
- Verify MLflow connection
- Check logs for registry errors

### Analytics missing data:
- Ensure sessions have records
- Check `ENABLE_SESSION_ANALYTICS=true`
- Verify session manager is initialized

## Future Enhancements

Possible future additions:
- Prompt A/B testing framework
- Session comparison dashboard
- Automated prompt optimization
- Performance benchmarking suite
- Multi-user session collaboration
- Session replay and debugging
