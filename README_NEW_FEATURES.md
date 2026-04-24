# 🚀 Getting Started with MLflow Prompt Versioning & Session Features

Welcome! This guide will help you quickly get started with the new prompt versioning and session management features in the GenAI Research Assistant.

## What's New?

### 🎯 Prompt Versioning
- **Track multiple versions** of your summarization prompts
- **Compare versions** to see what changed
- **Manage templates** for different summarization styles
- **See full history** of all prompt changes
- **Export prompts** for backup and sharing

### 📊 Session Management
- **Create sessions** to group related summarizations
- **Track user activity** and preferences
- **Analyze performance** across sessions
- **Export session data** for reporting
- **Organize work** by project or task

### 📈 Analytics & Reporting
- **View statistics** across all sessions
- **Analyze performance** by summarization style
- **Track prompt usage** patterns
- **Generate reports** in JSON and CSV
- **Compare performance** metrics

## Quick Start (5 Minutes)

### Step 1: Enable Features

Open or create `.env` file in your project root:

```bash
# Enable new features
ENABLE_PROMPT_VERSIONING=true
ENABLE_SESSIONS=true
ENABLE_SESSION_ANALYTICS=true
```

### Step 2: Start the App

```bash
streamlit run genai_research_assistant/app.py
```

### Step 3: Create a Session

1. Look for **"📊 Session Management"** in the sidebar
2. Click **"🆕 New Session"**
3. (Optional) Enter your user ID
4. Done! Your session is active

### Step 4: Summarize Text

1. Enter your text
2. Select summarization style
3. Click **"✨ Summarize"**
4. Summary is automatically saved to your session

### Step 5: View Analytics

1. After a few summarizations, click **"📈 Session Analytics"** tab
2. See your performance statistics
3. Click **"Generate Full Report"** to export data

## Common Workflows

### Workflow 1: Research Review Session

```
1. Create session named "literature_review_2024"
2. Summarize 5-10 research papers
3. Each summary saved with prompt version used
4. View analytics to see which prompts work best
5. Export to CSV for report
```

### Workflow 2: Compare Prompt Versions

```
1. Use "summarizer_concise" version 1
2. Do 5 summarizations, check performance
3. Click "🎯 Prompts" tab
4. Select "summarizer_concise" 
5. Compare v1 vs v2 in "Version Comparison"
6. See detailed differences
```

### Workflow 3: Track Team Performance

```
1. Everyone creates sessions with their username
2. All summarizations tracked in MLflow
3. Generate report showing team metrics
4. Compare performance across team members
5. Identify best practices and patterns
```

## File Locations

### Data Storage
- **Sessions**: `~/.mlflow_sessions/` (or `genai_research_assistant/sessions/`)
- **Reports**: `session_reports/` (generated on demand)
- **Config**: `.env` in project root

### Documentation Files
- `IMPLEMENTATION_SUMMARY.md` - Complete technical details
- `PROMPT_AND_SESSION_FEATURES.md` - Full feature documentation
- `QUICKSTART_PROMPTS_SESSIONS.md` - Detailed quick start
- `api_examples.py` - 9 runnable code examples

## Key Keyboard Shortcuts

| Action | Location |
|--------|----------|
| Create Session | Sidebar: "🆕 New Session" |
| End Session | Sidebar: "🔚 End Session" |
| View Analytics | Tab: "📈 Session Analytics" |
| Manage Prompts | Tab: "🎯 Prompts" |
| Compare Prompts | Tab: "🎯 Prompts" → "Version Comparison" |

## Configuration Reference

### Basic Settings (in .env)

```
# Enable/disable features
ENABLE_PROMPT_VERSIONING=true
ENABLE_SESSIONS=true
ENABLE_SESSION_ANALYTICS=true

# Session settings
SESSION_TIMEOUT_HOURS=24
MAX_INACTIVE_SESSIONS=100
SESSION_EXPORT_FORMAT=json

# Analytics settings
SESSION_ANALYTICS_EXPORT_INTERVAL=60
```

## API Quick Reference

### Using Sessions in Python

```python
from genai_research_assistant.summarizer import Summarizer

# Initialize
summarizer = Summarizer(enable_sessions=True)

# Create session
session_id = summarizer.create_session(
    user="alice@example.com",
    metadata={"project": "research"}
)

# Perform summarization (automatically recorded)
result = summarizer.summarize("Your text...")

# Get session summary
session_summary = summarizer.end_current_session()
print(f"Total: {session_summary['metrics']['total_summarizations']} summarizations")
```

### Using Prompts in Python

```python
from genai_research_assistant.prompt_manager import PromptManager

# Initialize
pm = PromptManager()

# Get a prompt
prompt = pm.get_prompt("summarizer_concise")
formatted = prompt.use_prompt("summarizer_concise", text="Your text...")

# Compare versions
comparison = pm.compare_versions("summarizer_concise", 1, 2)

# Export registry
registry = pm.export_prompt_registry()
```

### Using Analytics in Python

```python
from genai_research_assistant.session_manager import SessionManager
from genai_research_assistant.session_analytics import SessionAnalytics

# Initialize
sm = SessionManager()

# Get statistics
sessions = sm.list_sessions()
stats = SessionAnalytics.get_user_statistics(sessions)
print(f"Total summarizations: {stats['total_summarizations']}")

# Get performance by style
style_perf = SessionAnalytics.get_style_performance(sessions)
```

## Running Examples

Run one of 9 pre-built examples:

```bash
# Example 1: Basic prompt management
python api_examples.py 1

# Example 5: Multi-turn workflow
python api_examples.py 5

# Example 8: Report generation
python api_examples.py 8

# See all available examples
python api_examples.py
```

## Monitoring in MLflow

View all tracked operations in MLflow:

```bash
# Start MLflow UI
mlflow ui

# Access at http://localhost:5000
# Look for runs tagged with:
# - session=true
# - prompt_registry=true
# - comparison=true
```

## Troubleshooting

### Sessions not appearing
**Solution**: 
- Check `.env` has `ENABLE_SESSIONS=true`
- Restart the Streamlit app
- Check logs for errors

### Prompts not showing
**Solution**:
- Check `.env` has `ENABLE_PROMPT_VERSIONING=true`
- Verify MLflow is running
- Restart the Streamlit app

### Can't export reports
**Solution**:
- Ensure `session_reports/` directory is writable
- Create sessions with summarizations first
- Check logs for export errors

## Tips & Recommendations

### 💡 Best Practices

1. **Use meaningful session names**: "project_research_v1" instead of "session_1"
2. **Track user IDs**: "alice@company.com" for better attribution
3. **Review analytics regularly**: Check performance trends
4. **Export reports**: Keep backups for auditing
5. **Version your prompts**: Document changes with descriptions

### 🎯 Workflow Tips

1. **Research Sessions**: Create one per research topic
2. **Team Work**: Each team member uses their email as user ID
3. **A/B Testing**: Compare prompt versions systematically
4. **Performance Tracking**: Export metrics weekly
5. **Documentation**: Keep notes on what works best

### 📊 Analytics Tips

1. **Identify patterns**: Which prompts work best for different styles?
2. **Track efficiency**: Which summarizations are fastest?
3. **Token usage**: Monitor costs and optimize
4. **Team metrics**: Compare performance across team
5. **Trends**: Look for improvements over time

## Next Steps

1. **Enable features** in `.env`
2. **Start the app** and create a session
3. **Do a few summarizations**
4. **Check the analytics tab**
5. **Export a report**
6. **Read full documentation** for advanced features
7. **Run examples** to learn the API

## Getting Help

### Documentation
- **Quick Start**: `QUICKSTART_PROMPTS_SESSIONS.md`
- **Full Docs**: `PROMPT_AND_SESSION_FEATURES.md`
- **Technical**: `IMPLEMENTATION_SUMMARY.md`
- **Code Examples**: `api_examples.py`

### Common Questions

**Q: Where is my session saved?**
A: In `~/.mlflow_sessions/` (or configured `SESSION_PERSISTENCE_DIR`)

**Q: Can I disable these features?**
A: Yes, set `ENABLE_SESSIONS=false` or `ENABLE_PROMPT_VERSIONING=false` in `.env`

**Q: How do I export my data?**
A: Use the "📈 Session Analytics" tab → "Generate Full Report" button

**Q: Can I use the API programmatically?**
A: Yes, see `api_examples.py` for 9 examples

**Q: What if something breaks?**
A: Check the logs, ensure MLflow is running, verify `.env` settings

## Advanced Topics

Want to learn more? Check out:
- [Full Feature Documentation](PROMPT_AND_SESSION_FEATURES.md)
- [API Examples](api_examples.py)
- [Implementation Details](IMPLEMENTATION_SUMMARY.md)
- [MLflow Tracking](http://localhost:5000)

## Version Information

- **Feature Version**: 2.1.0
- **Status**: ✅ Production Ready
- **Last Updated**: April 24, 2024

---

**Need help?** Check the documentation files or run the examples to see how everything works!

Happy tracking! 🚀📊
