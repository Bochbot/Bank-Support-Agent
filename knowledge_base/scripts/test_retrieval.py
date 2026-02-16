"""
Test retrieval quality across all document categories.

This script validates that:
1. ChromaDB returns relevant chunks for diverse customer queries
2. Each result includes source document reference with page numbers (KB-05 requirement)
3. Table structure is preserved in retrieval results
4. Similarity scores indicate good retrieval quality

Based on PDF research Example 2 and original research patterns.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

from langchain_openai import OpenAIEmbeddings
from langchain_chroma import Chroma

# Load environment
load_dotenv()

# Configuration
CHROMA_DIR = Path("knowledge_base/data/chroma_db")

# Initialize embeddings (same as used for loading)
print("Initializing OpenAI embeddings...")
embeddings = OpenAIEmbeddings(
    model="text-embedding-3-small",
    api_key=os.getenv("OPENAI_API_KEY")
)

# Load existing vector store
print("Loading ChromaDB vector store...")
vector_store = Chroma(
    collection_name="banking_kb",
    embedding_function=embeddings,
    persist_directory=str(CHROMA_DIR)
)

# Check collection exists
collection_count = vector_store._collection.count()
print(f"Found {collection_count} chunks in vector store\n")

if collection_count == 0:
    print("[ERROR] ChromaDB is empty. Run load_documents.py first.")
    exit(1)

print("=" * 70)
print("Testing Retrieval Quality Across All Document Categories")
print("=" * 70)
print()

# Test queries covering all 8 document categories
test_queries = [
    "How do I open a savings account?",
    "What documents are required for a mortgage?",
    "What are the fees for wire transfers?",
    "How do I find branch locations and hours?",
    "What credit cards are available?",
    "What is the monthly maintenance fee for checking?",
    "What are the interest rates for savings?",
    "How do I open a checking account online?",
]

# Track statistics
total_queries = len(test_queries)
results_with_tables = 0
total_results = 0

for query_num, query in enumerate(test_queries, 1):
    print(f"Query {query_num}/{total_queries}: {query}")
    print("-" * 70)

    # Perform similarity search with scores
    results = vector_store.similarity_search_with_score(query, k=3)

    if not results:
        print("  [WARNING] No results returned!")
        print()
        continue

    for rank, (doc, score) in enumerate(results, 1):
        total_results += 1

        # Extract metadata
        source = doc.metadata.get('source', 'Unknown')
        page = doc.metadata.get('page', 'N/A')
        category = doc.metadata.get('category', 'N/A')

        # Check for table structure
        has_table = "|---|" in doc.page_content
        if has_table:
            results_with_tables += 1

        # Print result details
        print(f"\n  Result {rank}:")
        print(f"    Similarity Score: {score:.4f}")
        print(f"    Source: {source}, Page: {page}")
        print(f"    Category: {category}")
        print(f"    Has Table: {'Yes' if has_table else 'No'}")
        print(f"    Content Preview (first 200 chars):")

        # Show content preview
        content_preview = doc.page_content[:200].replace('\n', ' ')
        print(f"      {content_preview}...")

        # If has table, show a bit of the table structure
        if has_table:
            table_start = doc.page_content.find("|")
            table_preview = doc.page_content[table_start:table_start+150].split('\n')[:3]
            print(f"    Table Structure Preview:")
            for line in table_preview:
                if line.strip():
                    print(f"      {line[:80]}")

    print()

# Print summary
print("=" * 70)
print("Retrieval Quality Summary")
print("=" * 70)
print(f"Tested {total_queries} queries across all 8 document categories")
print(f"Total results returned: {total_results} (expected {total_queries * 3})")
print(f"Results with preserved table structure: {results_with_tables}/{total_results}")

if results_with_tables > 0:
    print(f"Table preservation rate: {results_with_tables / total_results * 100:.1f}%")

print()
print("[OK] Retrieval quality test complete!")
print()
print("Manual verification checklist:")
print("  [ ] Each query returns 3 relevant results")
print("  [ ] Source references include document name AND page number")
print("  [ ] Table-related queries return chunks with markdown table structure")
print("  [ ] Similarity scores are reasonable (typically 0.3-0.9)")
print("  [ ] Top results are clearly relevant to the query")
