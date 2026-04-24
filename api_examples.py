"""
API Examples: Prompt Versioning & Session Management

This file provides practical code examples for using the prompt versioning
and session management APIs programmatically.
"""

# ============================================================================
# EXAMPLE 1: Basic Prompt Management
# ============================================================================

def example_basic_prompts():
    """Example: Basic prompt registration and usage."""
    from genai_research_assistant.prompt_manager import PromptManager
    
    # Initialize
    pm = PromptManager(tracking_uri="http://localhost:5000")
    
    # Register a custom prompt
    prompt = pm.register_prompt(
        name="my_custom_prompt",
        template="Summarize this text in a professional tone:\n{text}",
        description="Custom professional summarization prompt",
        style="detailed",
        metadata={"author": "team", "version": "1.0"}
    )
    print(f"Registered prompt version: {prompt.version}")
    
    # Use the prompt
    formatted = pm.use_prompt(
        "my_custom_prompt",
        text="This is a long article about machine learning..."
    )
    print(f"Formatted prompt:\n{formatted}")
    
    # Get all versions
    all_versions = pm.get_all_versions("my_custom_prompt")
    print(f"Total versions: {len(all_versions)}")


# ============================================================================
# EXAMPLE 2: Prompt Version Comparison
# ============================================================================

def example_prompt_comparison():
    """Example: Compare different versions of a prompt."""
    from genai_research_assistant.prompt_manager import PromptManager
    
    pm = PromptManager()
    
    # Check existing versions
    versions = pm.get_all_versions("summarizer_concise")
    print(f"Found {len(versions)} versions of 'summarizer_concise'")
    
    # If we have multiple versions, compare them
    if len(versions) >= 2:
        comparison = pm.compare_versions("summarizer_concise", 1, 2)
        print(f"Version 1 length: {comparison['template_length1']}")
        print(f"Version 2 length: {comparison['template_length2']}")
        print(f"Change in characters: {comparison['template_change']}")


# ============================================================================
# EXAMPLE 3: Session Management Basics
# ============================================================================

def example_basic_sessions():
    """Example: Create session and record summarizations."""
    from genai_research_assistant.session_manager import SessionManager
    from genai_research_assistant.summarizer import Summarizer
    
    # Initialize
    sm = SessionManager()
    summarizer = Summarizer(enable_sessions=True)
    
    # Create a session for a research project
    session_id = summarizer.create_session(
        user="researcher@example.com",
        metadata={"project": "nlp_research", "team": "ai_team"}
    )
    print(f"Created session: {session_id}")
    
    # Perform multiple summarizations in the same session
    texts = [
        "Machine learning is a subset of artificial intelligence...",
        "Natural language processing focuses on text understanding...",
        "Deep learning uses neural networks with multiple layers..."
    ]
    
    for i, text in enumerate(texts, 1):
        result = summarizer.summarize(text, style="concise")
        
        # Record to session
        record_id = summarizer.record_to_session(
            result=result,
            prompt_name="summarizer_concise",
            prompt_version=1
        )
        print(f"Recorded text {i} to session: {record_id}")
    
    # End session
    session_summary = summarizer.end_current_session()
    print(f"Session ended. Total summarizations: {session_summary['metrics']['total_summarizations']}")


# ============================================================================
# EXAMPLE 4: Session Analytics
# ============================================================================

def example_session_analytics():
    """Example: Analyze session performance."""
    from genai_research_assistant.session_manager import SessionManager
    from genai_research_assistant.session_analytics import SessionAnalytics, AnalyticsExporter
    from pathlib import Path
    
    # Initialize
    sm = SessionManager()
    
    # Get all sessions
    sessions = sm.list_sessions()
    
    # Overall statistics
    stats = SessionAnalytics.get_user_statistics(sessions)
    print(f"Total sessions: {stats['session_count']}")
    print(f"Total summarizations: {stats['total_summarizations']}")
    print(f"Total tokens: {stats['total_tokens']:,}")
    print(f"Average duration: {stats['average_duration_ms']:.2f}ms")
    
    # Performance by style
    style_perf = SessionAnalytics.get_style_performance(sessions)
    print("\nPerformance by style:")
    for style, metrics in style_perf.items():
        print(f"  {style}: {metrics['count']} times, "
              f"avg {metrics['average_duration_ms']:.2f}ms, "
              f"efficiency {metrics['efficiency_ratio']:.3f}")
    
    # Export results
    export_dir = Path("./analytics")
    AnalyticsExporter.export_to_csv_sessions(sessions, export_dir / "sessions.csv")
    print(f"Exported sessions to {export_dir / 'sessions.csv'}")


# ============================================================================
# EXAMPLE 5: Full Workflow - Multi-turn Conversation
# ============================================================================

def example_multi_turn_workflow():
    """Example: Multi-turn research workflow with sessions."""
    from genai_research_assistant.summarizer import Summarizer
    from genai_research_assistant.session_manager import SessionManager
    
    # Initialize
    summarizer = Summarizer(enable_sessions=True)
    sm = SessionManager()
    user = "researcher_alice"
    
    # Create session
    session_id = summarizer.create_session(
        user=user,
        metadata={"task": "research_review", "date": "2024-04-24"}
    )
    print(f"Starting research session: {session_id}")
    
    # Turn 1: Get concise overview
    print("\n--- Turn 1: Concise Overview ---")
    text1 = """
    Machine Learning (ML) is a subset of artificial intelligence that enables 
    systems to learn and improve from experience without being explicitly programmed. 
    It focuses on developing algorithms that can access data and use it to learn 
    and make decisions without human intervention. There are three main types of machine learning: 
    supervised learning, unsupervised learning, and reinforcement learning.
    """
    
    result1 = summarizer.summarize(text1, style="concise")
    summarizer.record_to_session(
        result1,
        prompt_name="summarizer_concise",
        prompt_version=1
    )
    print(f"Summary: {result1.final_summary[:100]}...")
    print(f"Tokens: {result1.total_input_tokens}→{result1.total_output_tokens}")
    
    # Turn 2: Get detailed analysis
    print("\n--- Turn 2: Detailed Analysis ---")
    text2 = """
    Large Language Models (LLMs) are neural network models trained on vast amounts 
    of text data. They can generate human-like text and perform various NLP tasks. 
    Models like GPT-4 and Claude have revolutionized the field of AI. They use the 
    Transformer architecture with attention mechanisms.
    """
    
    result2 = summarizer.summarize(text2, style="detailed")
    summarizer.record_to_session(
        result2,
        prompt_name="summarizer_detailed",
        prompt_version=1
    )
    print(f"Summary: {result2.final_summary[:100]}...")
    
    # Turn 3: Get bullet points
    print("\n--- Turn 3: Bullet Points ---")
    text3 = """
    Blockchain is a distributed ledger technology that maintains records across 
    many computers. Each block contains a cryptographic hash of the previous block, 
    creating an immutable chain. Key features include decentralization, transparency, 
    and immutability.
    """
    
    result3 = summarizer.summarize(text3, style="bullet_points")
    summarizer.record_to_session(
        result3,
        prompt_name="summarizer_bullet_points",
        prompt_version=1
    )
    print(f"Summary: {result3.final_summary[:100]}...")
    
    # End session and get summary
    print("\n--- Session Summary ---")
    session_summary = summarizer.end_current_session()
    
    session = sm.get_session(session_id)
    metrics = session.metrics
    
    print(f"Total interactions: {metrics.total_summarizations}")
    print(f"Total tokens: {metrics.total_input_tokens}→{metrics.total_output_tokens}")
    print(f"Total duration: {metrics.total_duration_ms:.0f}ms")
    print(f"By style: {metrics.summarizations_by_style}")


# ============================================================================
# EXAMPLE 6: Prompt Versioning Workflow
# ============================================================================

def example_prompt_versioning_workflow():
    """Example: Develop and test prompt versions."""
    from genai_research_assistant.prompt_manager import PromptManager
    from genai_research_assistant.summarizer import Summarizer
    from genai_research_assistant.session_analytics import SessionAnalytics, AnalyticsExporter
    from pathlib import Path
    
    pm = PromptManager()
    summarizer = Summarizer(enable_prompt_versioning=True)
    
    # Version 1: Basic prompt
    print("=== Testing Prompt Version 1 ===")
    
    session1 = summarizer.create_session(user="test_user", metadata={"version": 1})
    
    test_text = "Your long text here..."
    result1 = summarizer.summarize(test_text, style="concise")
    summarizer.record_to_session(result1, prompt_name="test_prompt", prompt_version=1)
    
    end1 = summarizer.end_current_session()
    print(f"V1 Performance: {end1['metrics']['average_duration_ms']:.2f}ms per summary")
    
    # Version 2: Improved prompt
    print("\n=== Testing Prompt Version 2 ===")
    
    # Update the prompt
    v2_prompt = pm.update_prompt(
        name="test_prompt",
        template="Improved template for better results...",
        description="Version 2: Improved template with better instructions"
    )
    
    session2 = summarizer.create_session(user="test_user", metadata={"version": 2})
    
    result2 = summarizer.summarize(test_text, style="concise")
    summarizer.record_to_session(result2, prompt_name="test_prompt", prompt_version=2)
    
    end2 = summarizer.end_current_session()
    print(f"V2 Performance: {end2['metrics']['average_duration_ms']:.2f}ms per summary")
    
    # Compare versions
    print("\n=== Comparison ===")
    comparison = pm.compare_versions("test_prompt", 1, 2)
    print(f"Template changes: {comparison['template_change']} characters")


# ============================================================================
# EXAMPLE 7: User-specific Analytics
# ============================================================================

def example_user_analytics():
    """Example: Get analytics for specific user."""
    from genai_research_assistant.session_manager import SessionManager
    from genai_research_assistant.session_analytics import SessionAnalytics
    
    sm = SessionManager()
    
    user_id = "researcher_alice"
    
    # Get user's sessions
    user_sessions = sm.get_sessions_by_user(user_id)
    print(f"Sessions for {user_id}: {len(user_sessions)}")
    
    # Get statistics
    stats = SessionAnalytics.get_user_statistics(user_sessions)
    
    print(f"\n{user_id} Statistics:")
    print(f"  Sessions: {stats['session_count']}")
    print(f"  Total summarizations: {stats['total_summarizations']}")
    print(f"  Total input tokens: {stats['total_input_tokens']:,}")
    print(f"  Total output tokens: {stats['total_output_tokens']:,}")
    print(f"  Average duration: {stats['average_duration_ms']:.2f}ms")
    
    # Show preferred styles
    print(f"\n  Preferred styles:")
    for style, count in stats['summarizations_by_style'].items():
        print(f"    {style}: {count} times")


# ============================================================================
# EXAMPLE 8: Report Generation and Export
# ============================================================================

def example_report_generation():
    """Example: Generate comprehensive analytics report."""
    from genai_research_assistant.session_manager import SessionManager
    from genai_research_assistant.prompt_manager import PromptManager
    from genai_research_assistant.session_analytics import AnalyticsExporter
    from pathlib import Path
    
    sm = SessionManager()
    pm = PromptManager()
    
    # Generate report
    report_dir = Path("./reports") / "2024-04-24"
    report_files = AnalyticsExporter.generate_report(sm, pm, report_dir)
    
    print(f"Report generated in: {report_dir}")
    print(f"\nGenerated files:")
    for report_name, filepath in report_files.items():
        print(f"  {report_name}: {filepath}")


# ============================================================================
# EXAMPLE 9: Custom Analytics
# ============================================================================

def example_custom_analytics():
    """Example: Perform custom analysis on sessions."""
    from genai_research_assistant.session_manager import SessionManager
    
    sm = SessionManager()
    sessions = sm.list_sessions()
    
    # Find sessions with highest token usage
    print("=== High Token Usage Sessions ===")
    sorted_sessions = sorted(
        sessions,
        key=lambda s: s.metrics.total_tokens,
        reverse=True
    )
    
    for session in sorted_sessions[:5]:
        print(f"{session.session_id[:12]}: {session.metrics.total_tokens:,} tokens "
              f"({session.metrics.total_summarizations} summarizations)")
    
    # Find fastest summarizations
    print("\n=== Fastest Summarizations ===")
    all_records = []
    for session in sessions:
        all_records.extend(session.records)
    
    sorted_records = sorted(
        all_records,
        key=lambda r: r.duration_ms
    )
    
    for record in sorted_records[:5]:
        print(f"{record.style}: {record.duration_ms:.2f}ms "
              f"({record.input_tokens}→{record.output_tokens} tokens)")


# ============================================================================
# MAIN: Run Examples
# ============================================================================

if __name__ == "__main__":
    import sys
    
    examples = {
        "1": ("Basic Prompts", example_basic_prompts),
        "2": ("Prompt Comparison", example_prompt_comparison),
        "3": ("Basic Sessions", example_basic_sessions),
        "4": ("Session Analytics", example_session_analytics),
        "5": ("Multi-turn Workflow", example_multi_turn_workflow),
        "6": ("Prompt Versioning", example_prompt_versioning_workflow),
        "7": ("User Analytics", example_user_analytics),
        "8": ("Report Generation", example_report_generation),
        "9": ("Custom Analytics", example_custom_analytics),
    }
    
    if len(sys.argv) > 1:
        example_num = sys.argv[1]
        if example_num in examples:
            name, func = examples[example_num]
            print(f"\n{'='*60}")
            print(f"Running Example {example_num}: {name}")
            print(f"{'='*60}\n")
            try:
                func()
                print(f"\n{'='*60}")
                print(f"Example {example_num} completed successfully!")
                print(f"{'='*60}\n")
            except Exception as e:
                print(f"\nError running example: {e}")
                import traceback
                traceback.print_exc()
        else:
            print(f"Unknown example: {example_num}")
    else:
        print("Available examples:")
        for num, (name, _) in examples.items():
            print(f"  {num}. {name}")
        print(f"\nUsage: python api_examples.py <example_number>")
