# Quick Start: Prompt Versioning & Session Features

## Getting Started

### 1. Enable Features in `.env`

```bash
# Add or update in your .env file:
ENABLE_PROMPT_VERSIONING=true
ENABLE_SESSIONS=true
ENABLE_SESSION_ANALYTICS=true
```

### 2. Run the Application

```bash
streamlit run app.py
```

## Using Sessions

### Creating a Session

1. Open the Streamlit app
2. Click **🆕 New Session** in the sidebar
3. (Optional) Enter your user ID
4. The session ID will appear in the sidebar

### Recording Summarizations

Once a session is active:
1. Enter text to summarize
2. Click **✨ Summarize**
3. The summarization is automatically recorded in the session
4. Check **📈 Session Analytics** tab to see session stats

### Ending a Session

1. Click **🔚 End Session** in the sidebar
2. Session is closed and persisted

## Using Prompt Versioning

### Viewing Prompts

1. Look at the **🎯 Prompt Versions** section in the sidebar
2. Select any prompt from the dropdown
3. Choose a specific version

### Prompt Styles Available

- **concise**: 1-2 sentence summaries
- **detailed**: Full detailed summaries
- **bullet_points**: Bullet point summaries
- **executive_summary**: Executive format

### Comparing Prompt Versions

1. Go to **🎯 Prompts** tab
2. Use the "Version Comparison" tool
3. Select two versions to compare
4. Click **Compare** to see differences

## Viewing Analytics

### Session Analytics Tab

1. Click **📈 Session Analytics** tab
2. View:
   - Total sessions and summarizations
   - Total tokens used
   - Performance by summarization style
   - Session history table

### Generating Reports

1. In **📈 Session Analytics** tab
2. Click **Generate Full Report**
3. Reports are saved to `session_reports/` directory

### Report Contents

- `session_statistics.json` - Overall statistics
- `style_performance.json` - Performance by style
- `prompt_usage_statistics.json` - Prompt usage tracking
- `sessions.csv` - All sessions in CSV format
- `summarization_records.csv` - Individual records
- `prompt_registry.json` - All registered prompts

## Using Prompts Tab

1. Click **🎯 Prompts** tab
2. View all available prompts with versions
3. Expand any prompt to see the full template
4. Use the comparison tool to compare versions
5. Export the prompt registry as JSON

## Example Workflow

### Scenario: Multi-turn Research Session

```
1. Create New Session
   - User: "researcher_alice"
   
2. First Summarization
   - Style: "detailed"
   - Selected Prompt: "summarizer_detailed" v1
   - Text: Article 1
   - Result logged to session
   
3. Second Summarization
   - Style: "bullet_points"
   - Selected Prompt: "summarizer_bullet_points" v1
   - Text: Article 2
   - Result logged to session
   
4. View Analytics
   - See all summarizations in session
   - Compare performance metrics
   
5. End Session
   - Click "End Session"
   - Session is persisted for future reference
   
6. Export Report
   - Generate full report with all metrics
   - Download CSV files for analysis
```

## Data Files

### Sessions Location
- Default: `~/.mlflow_sessions/`
- Each session saved as `{session_id}.json`

### Analytics Reports
- Location: `session_reports/` (generated on demand)

### Configuration
- Update settings in `.env` file
- Restart app for changes to take effect

## Monitoring in MLflow

1. Open MLflow UI:
   ```bash
   mlflow ui
   ```

2. View experiment runs with tags:
   - `session=true` - Session-related runs
   - `prompt_registry=true` - Prompt operations
   - `comparison=true` - Version comparisons

3. Check artifacts for:
   - Session metadata
   - Prompt templates
   - Comparison results

## Common Tasks

### Export All Sessions

1. Go to **📈 Session Analytics**
2. Click **Generate Full Report**
3. Download `sessions.csv`

### Compare Session Performance

1. Generate report
2. Review `style_performance.json`
3. Compare metrics across sessions

### Update Prompts

1. Create new prompt version (in code/API)
2. New version appears in sidebar dropdown
3. Use in summarizations
4. Track performance in analytics

### Track User Activity

1. Create sessions with user IDs
2. Run summarizations
3. Export reports filtering by user
4. Analyze usage patterns

## Troubleshooting

### Session not showing up
- Check sidebar for "Active: {session_id}"
- Verify `ENABLE_SESSIONS=true` in .env
- Restart app

### Prompts not appearing
- Verify `ENABLE_PROMPT_VERSIONING=true` in .env
- Check summarizer initialization logs
- Restart app

### Analytics tab missing
- Enable both `ENABLE_SESSIONS=true` and `ENABLE_PROMPT_VERSIONING=true` for all features
- Click refresh on sidebar

### Can't export reports
- Check `session_reports/` directory is writable
- Verify sessions have summarizations
- Check logs for export errors

## Tips & Tricks

1. **Session Organization**
   - Use meaningful user IDs (e.g., "team_name" or "project_code")
   - Create separate sessions for different tasks

2. **Prompt Management**
   - Keep prompt descriptions up-to-date
   - Export registry regularly for backup
   - Compare versions before updating

3. **Analytics**
   - Export reports at regular intervals
   - Use CSV exports for spreadsheet analysis
   - Monitor token usage for cost tracking

4. **MLflow Dashboard**
   - Filter by tags to find specific runs
   - Review artifacts for detailed information
   - Use metrics for performance comparison
