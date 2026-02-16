"""
Validate table preservation in converted markdown files.

This script implements quality validation before embedding (PDF research Example 4).
Critical for banking documents where table structure must be preserved.
"""

from pathlib import Path
import re
import sys


def validate_markdown_quality(markdown_text, filename):
    """
    Validate markdown quality for banking documents.

    Args:
        markdown_text: Markdown content to validate
        filename: Source filename for context

    Returns:
        (is_valid, warnings): Tuple of validation status and warning list
    """
    warnings = []

    # Check 1: Minimum length (not empty/failed extraction)
    if len(markdown_text) < 500:
        warnings.append("[WARNING]  Very short output - possible failed extraction")

    # Check 2: Count markdown tables
    table_count = markdown_text.count("|---|")  # Markdown table separator

    # For fee/rate/loan documents, expect at least 1 table
    if any(keyword in filename.lower() for keyword in ["fee", "rate", "loan", "schedule"]):
        if table_count < 1:
            warnings.append(f"[WARNING]  Expected tables in {filename}, found {table_count}")

    # Check 3: Encoding issues (replacement characters)
    if "�" in markdown_text or "\ufffd" in markdown_text:
        warnings.append("[WARNING]  Encoding issues detected (replacement characters)")

    # Check 4: Currency values intact
    currency_pattern = r'\$\d+(?:,\d{3})*(?:\.\d{2})?'
    currency_matches = re.findall(currency_pattern, markdown_text)

    # Fee documents should have currency values
    if "fee" in filename.lower() and len(currency_matches) < 1:
        warnings.append(f"[WARNING]  Expected currency values in fee doc, found {len(currency_matches)}")

    # Check 5: Headers present (structured document)
    header_count = markdown_text.count("##")
    if header_count < 1:
        warnings.append(f"[WARNING]  Few headers detected ({header_count}) - check structure")

    is_valid = len(warnings) == 0
    return is_valid, warnings


def main():
    """Validate all processed markdown files."""
    processed_dir = Path("knowledge_base/documents/processed")

    if not processed_dir.exists():
        print(f"[ERROR] Directory not found: {processed_dir}")
        print("   Run load_documents.py first to generate processed markdown files")
        sys.exit(1)

    md_files = list(processed_dir.glob("*.md"))

    if not md_files:
        print(f"[ERROR] No markdown files found in {processed_dir}")
        print("   Run load_documents.py first to generate processed markdown files")
        sys.exit(1)

    print(f"Validating {len(md_files)} markdown files...\n")

    all_valid = True
    validation_results = []

    for md_file in md_files:
        try:
            markdown_text = md_file.read_text(encoding="utf-8")
        except Exception as e:
            print(f"[ERROR] Error reading {md_file.name}: {e}")
            all_valid = False
            continue

        is_valid, warnings = validate_markdown_quality(markdown_text, md_file.name)

        # Count tables and headers
        table_count = markdown_text.count("|---|")
        header_count = markdown_text.count("##")

        # Print file statistics
        print(f"{md_file.name}:")
        print(f"  Length: {len(markdown_text):,} chars")
        print(f"  Tables: {table_count}")
        print(f"  Headers: {header_count}")

        if warnings:
            all_valid = False
            for warning in warnings:
                print(f"  {warning}")
        else:
            print("  [OK] Validation passed")

        print()

        validation_results.append({
            "filename": md_file.name,
            "valid": is_valid,
            "tables": table_count,
            "headers": header_count,
            "length": len(markdown_text)
        })

    # Print summary
    print("=" * 60)
    valid_count = sum(1 for r in validation_results if r["valid"])
    total_count = len(validation_results)

    if all_valid:
        print(f"[OK] {valid_count}/{total_count} files validated successfully")
        sys.exit(0)
    else:
        print(f"[WARNING]  {valid_count}/{total_count} files validated successfully")
        print(f"   {total_count - valid_count} files have warnings")
        sys.exit(1)


if __name__ == "__main__":
    main()
