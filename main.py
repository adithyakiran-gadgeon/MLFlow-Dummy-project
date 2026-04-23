"""
Main entry point for GenAI Summarizer
Demonstrates summarization workflow with iterative refinement and MLflow tracking.
"""
#
import logging
import json
import sys
from pathlib import Path

import mlflow

# Ensure the project root is in sys.path for package imports
PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT.parent) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT.parent))

from genai_research_assistant.config import MLFLOW_TRACKING_URI, MLFLOW_EXPERIMENT_NAME
from genai_research_assistant.summarizer import Summarizer

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


def main():
    """Main workflow: Initialize summarizer and run summarizations."""
    
    # Configure MLflow
    mlflow.set_tracking_uri(MLFLOW_TRACKING_URI)
    mlflow.set_experiment(MLFLOW_EXPERIMENT_NAME)
    
    logger.info(f"MLflow Tracking URI: {MLFLOW_TRACKING_URI}")
    logger.info(f"Experiment: {MLFLOW_EXPERIMENT_NAME}")
    
    # Sample documents to summarize
    sample_texts = {
        "machine_learning": """Machine Learning (ML) is a subset of artificial intelligence that enables 
        systems to learn and improve from experience without being explicitly programmed. 
        It focuses on developing algorithms that can access data and use it to learn 
        and make decisions without human intervention. There are three main types of machine learning: 
        supervised learning, unsupervised learning, and reinforcement learning. Supervised learning involves 
        training algorithms on labeled data, where each example has an input and a corresponding output. 
        Unsupervised learning works with unlabeled data to discover hidden patterns. Reinforcement learning 
        trains algorithms through interaction with an environment using rewards and penalties. Applications 
        include image recognition, natural language processing, recommendation systems, predictive analytics, 
        and many more. Key algorithms include decision trees, random forests, support vector machines, 
        neural networks, and deep learning models. The success of ML depends on data quality, feature 
        engineering, model selection, and hyperparameter tuning.""",
        
        "large_language_models": """Large Language Models (LLMs) are neural network models trained on vast amounts 
        of text data from the internet and other sources. They can generate human-like text and perform various 
        Natural Language Processing (NLP) tasks including translation, question answering, summarization, and code generation. 
        Models like GPT-4, Claude, and Llama have revolutionized the field of AI and natural language understanding. 
        LLMs use the Transformer architecture, which employs attention mechanisms to process and generate sequences of text. 
        They are trained using unsupervised learning on massive datasets containing billions or trillions of tokens. 
        The scale of these models is crucial to their capabilities - larger models generally perform better on most tasks. 
        However, larger models also require more computational resources for training and inference. Fine-tuning and prompt 
        engineering are techniques used to adapt LLMs for specific tasks. Concerns about LLMs include hallucination, bias, 
        computational costs, and environmental impact. They have found wide applications in content creation, customer service, 
        coding assistance, research, and many other domains.""",
        
        "blockchain_technology": """Blockchain is a distributed ledger technology that maintains a record of transactions 
        across many computers. Each block in the chain contains a cryptographic hash of the previous block, creating an 
        immutable chain. Blockchain's key features include decentralization, transparency, immutability, and security. 
        Bitcoin, the first cryptocurrency, popularized blockchain technology. Since then, blockchain has been applied 
        beyond cryptocurrencies to supply chain management, smart contracts, digital identity, and voting systems. 
        Ethereum introduced smart contracts - self-executing contracts with terms written as code. Different consensus 
        mechanisms like Proof of Work and Proof of Stake secure blockchain networks. Challenges include scalability, 
        energy consumption, regulatory uncertainty, and integration with existing systems. Despite criticisms, blockchain 
        technology continues to evolve and find new applications across various industries.""",
    }
    
    # ========== Initialize Summarizer ==========
    logger.info("\n=== Initializing Summarizer ===")
    summarizer = Summarizer(
        temperature=0.7,
        top_p=0.9,
        max_tokens=1024,
    )
    logger.info(f"Summarizer ready with model: {summarizer.model_id}")
    
    # ========== Run Summarizations ==========
    logger.info("\n=== Running Summarizations ===")
    
    # Test Case 1: Concise summary
    logger.info("\n--- Test 1: Concise Summary (1 iteration) ---")
    result1 = summarizer.summarize(
        text=sample_texts["machine_learning"],
        style="concise",
        num_iterations=1,
    )
    logger.info(f"Summary: {result1.final_summary}")
    logger.info(f"Tokens used: {result1.total_tokens} | Duration: {result1.total_duration_ms:.2f}ms")
    
    # Log to MLflow
    summarizer.log_to_mlflow(result1, run_name="ml_concise_summary")
    
    # Display JSON output
    print("\n" + "="*80)
    print("TEST 1: CONCISE SUMMARY (JSON OUTPUT)")
    print("="*80)
    print(Summarizer.result_to_json(result1))
    
    # Test Case 2: Detailed summary with iterations
    logger.info("\n--- Test 2: Detailed Summary (2 iterations) ---")
    result2 = summarizer.summarize(
        text=sample_texts["large_language_models"],
        style="detailed",
        num_iterations=2,
    )
    logger.info(f"Summary: {result2.final_summary}")
    logger.info(f"Tokens used: {result2.total_tokens} | Duration: {result2.total_duration_ms:.2f}ms")
    
    # Log to MLflow
    summarizer.log_to_mlflow(result2, run_name="llm_detailed_summary_iterative")
    
    # Display JSON output
    print("\n" + "="*80)
    print("TEST 2: DETAILED SUMMARY WITH 2 ITERATIONS (JSON OUTPUT)")
    print("="*80)
    print(Summarizer.result_to_json(result2))
    
    # Test Case 3: Bullet points with iterations
    logger.info("\n--- Test 3: Bullet Points (2 iterations) ---")
    result3 = summarizer.summarize(
        text=sample_texts["blockchain_technology"],
        style="bullet_points",
        num_iterations=2,
    )
    logger.info(f"Summary: {result3.final_summary}")
    logger.info(f"Tokens used: {result3.total_tokens} | Duration: {result3.total_duration_ms:.2f}ms")
    
    # Log to MLflow
    summarizer.log_to_mlflow(result3, run_name="blockchain_bullet_points_iterative")
    
    # Display JSON output
    print("\n" + "="*80)
    print("TEST 3: BULLET POINTS SUMMARY WITH 2 ITERATIONS (JSON OUTPUT)")
    print("="*80)
    print(Summarizer.result_to_json(result3))
    
    logger.info("\n=== All Summarizations Completed ===")
    logger.info(f"Results logged to MLflow at: {MLFLOW_TRACKING_URI}")
    logger.info("Go to MLflow UI to view detailed metrics, artifacts, and tracking data")


if __name__ == "__main__":
    main()
