"""
Load banking PDFs into ChromaDB using PyMuPDF4LLM for layout-preserving markdown conversion.

This script:
1. Converts PDFs to markdown using PyMuPDF4LLM (preserves tables, layout)
2. Saves markdown files for inspection (validation requirement)
3. Chunks documents using MarkdownHeaderTextSplitter
4. Embeds chunks using OpenAI text-embedding-3-small
5. Persists to ChromaDB vector store

Based on PDF research Pattern 1 and Pattern 2 (PyMuPDF4LLM + LangChain integration)
"""

import os
from pathlib import Path
from dotenv import load_dotenv

import pymupdf4llm
from langchain_core.documents import Document
from langchain_text_splitters import MarkdownHeaderTextSplitter, RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings
from langchain_chroma import Chroma

# Load environment
load_dotenv()

# Configuration
RAW_PDFS_DIR = Path("knowledge_base/documents/pdfs")
PROCESSED_DIR = Path("knowledge_base/documents/processed")
CHROMA_DIR = Path("knowledge_base/data/chroma_db")

# Create processed directory
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

# Initialize embeddings
print("Initializing OpenAI embeddings...")
embeddings = OpenAIEmbeddings(
    model="text-embedding-3-small",
    api_key=os.getenv("OPENAI_API_KEY")
)

# Initialize vector store
print("Initializing ChromaDB vector store...")
vector_store = Chroma(
    collection_name="banking_kb",
    embedding_function=embeddings,
    persist_directory=str(CHROMA_DIR)
)

# Check if already loaded
existing_count = vector_store._collection.count()
if existing_count > 0:
    print(f"[OK] Knowledge base already loaded with {existing_count} chunks")
    print(f"  To reload, delete {CHROMA_DIR} and run again")
    exit(0)

print("\n" + "=" * 60)
print("Step 1: Converting PDFs to markdown with PyMuPDF4LLM...")
print("=" * 60 + "\n")

pdf_files = list(RAW_PDFS_DIR.glob("*.pdf"))
all_documents = []

for pdf_file in pdf_files:
    print(f"Processing {pdf_file.name}...")

    # Convert PDF to markdown with page metadata using PyMuPDF4LLM
    # This preserves table structure, headers, and visual layout
    page_chunks = pymupdf4llm.to_markdown(str(pdf_file), page_chunks=True)

    # Convert to LangChain Documents with metadata
    for page_info in page_chunks:
        doc = Document(
            page_content=page_info["text"],
            metadata={
                "source": pdf_file.name,
                "category": pdf_file.stem,
                "page": page_info["metadata"]["page"],
            }
        )
        all_documents.append(doc)

    # Save full markdown for inspection and validation
    full_markdown = pymupdf4llm.to_markdown(str(pdf_file))
    output_path = PROCESSED_DIR / f"{pdf_file.stem}.md"
    output_path.write_text(full_markdown, encoding="utf-8")

    # Log statistics
    table_count = full_markdown.count("|---|")
    header_count = full_markdown.count("##")
    print(f"  [OK] Converted to markdown: {len(full_markdown):,} chars, {table_count} tables, {header_count} headers")

print(f"\n[OK] Parsed {len(all_documents)} pages from {len(pdf_files)} PDFs")
print(f"  Markdown files saved to: {PROCESSED_DIR}")

print("\n" + "=" * 60)
print("Step 2: Chunking documents with header-aware splitting...")
print("=" * 60 + "\n")

# Configure header-based splitter (preserves table integrity)
headers_to_split_on = [
    ("#", "Title"),
    ("##", "Section"),
    ("###", "Subsection"),
]

markdown_splitter = MarkdownHeaderTextSplitter(
    headers_to_split_on=headers_to_split_on,
    strip_headers=False  # Keep headers for context
)

# Secondary splitter for oversized sections
text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=800,
    chunk_overlap=100
)

# Chunk all documents while preserving metadata
final_chunks = []
for doc in all_documents:
    # Split by markdown headers first
    try:
        header_chunks = markdown_splitter.split_text(doc.page_content)
    except Exception as e:
        # Fallback to direct text splitting if header splitting fails
        print(f"  Warning: Header splitting failed for {doc.metadata.get('source', 'unknown')}, using fallback")
        header_chunks = [doc]

    # Preserve page metadata
    for chunk in header_chunks:
        if hasattr(chunk, 'metadata'):
            chunk.metadata.update(doc.metadata)
        else:
            # If split_text returns plain strings, wrap in Document
            chunk = Document(page_content=str(chunk), metadata=doc.metadata.copy())

    # Apply secondary chunking if sections too large
    final_chunks.extend(text_splitter.split_documents(header_chunks if header_chunks else [doc]))

print(f"[OK] Created {len(final_chunks)} semantic chunks")

print("\n" + "=" * 60)
print("Step 3: Embedding and storing in ChromaDB...")
print("=" * 60 + "\n")

# Add documents to vector store
print(f"Embedding {len(final_chunks)} chunks with OpenAI text-embedding-3-small...")
vector_store.add_documents(
    documents=final_chunks,
    ids=[f"chunk_{i}" for i in range(len(final_chunks))]
)

print("\n" + "=" * 60)
print("[OK] Knowledge base loaded successfully!")
print("=" * 60)
print(f"  Documents: {len(pdf_files)} PDFs")
print(f"  Pages: {len(all_documents)}")
print(f"  Chunks: {len(final_chunks)}")
print(f"  Storage: {CHROMA_DIR}")
print(f"  Markdown: {PROCESSED_DIR}")
