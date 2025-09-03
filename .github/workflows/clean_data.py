import os
import re

# Map raw Gutenberg author names to your training class names
AUTHOR_MAP = {
    "Charlotte Brontë": "Charlotte",
    "Emily Brontë": "Emily",
    "Anne Brontë": "Anne"
}

RAW_FOLDER = "/home/claud/authorship_attribution/data/raw_data"
CLEAN_FOLDER = "/home/claud/authorship_attribution/data/cleaned_data"

def clean_gutenberg_file_auto(input_path, output_path):
    with open(input_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    # Find and normalize author name
    raw_author = None
    for line in lines[:50]:  # Look only in first 50 lines
        match = re.search(r"Author:\s*(.+)", line, re.IGNORECASE)
        if match:
            raw_author = match.group(1).strip()
            break

    if not raw_author:
        raise ValueError(f"Author not found in {input_path}")

    normalized_author = AUTHOR_MAP.get(raw_author, raw_author)
    
    # Find the start of the chapter
    start_index = None
    chapter_markers = [
        r"^CHAPTER\s+I\b", r"^Chapter\s+I\b",
        r"^CHAPTER\s+1\b", r"^Chapter\s+1\b",
        r"^BOOK\s+I\b", r"^Book\s+I\b"
    ]
    for i, line in enumerate(lines):
        if any(re.match(marker, line.strip()) for marker in chapter_markers):
            start_index = i
            break
    if start_index is None:
        raise ValueError(f"Chapter start not found in {input_path}")

    # Remove Gutenberg license ending
    end_index = None
    for i, line in enumerate(lines):
        if "*** END OF" in line.upper():
            end_index = i
            break
    if end_index is None:
        end_index = len(lines)

    # Extract main content
    content_lines = lines[start_index:end_index]

    # Join lines into one text block
    text = " ".join(content_lines)

    # Normalize whitespace (convert multiple spaces/newlines to a single space)
    text = re.sub(r'\s+', ' ', text)

    # Convert to lowercase
    text = text.lower()

    # Remove punctuation
    """text = re.sub(r'[^\w\s]', '', text)""" # Uncomment if you want to remove punctuation

    # Split text back into lines of reasonable length (optional, e.g., 80 chars)
    max_line_length = 80
    cleaned_lines = [f"#Author: {normalized_author}\n"]
    while text:
        line = text[:max_line_length]
        cleaned_lines.append(line + '\n')
        text = text[max_line_length:]

    # Ensure output directory exists
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    # Write cleaned text
    with open(output_path, 'w', encoding='utf-8') as f:
        f.writelines(cleaned_lines)

# Clean all raw text files and save to cleaned_data folder.
def clean_all_raw():
    for filename in os.listdir(RAW_FOLDER):
        if filename.lower().endswith(".txt"):
            in_path = os.path.join(RAW_FOLDER, filename)
            out_path = os.path.join(CLEAN_FOLDER, filename)
            clean_gutenberg_file_auto(in_path, out_path)
            print(f"Cleaned: {filename}")

# When the script is run directly, start cleaning all raw data files
if __name__ == "__main__":
    clean_all_raw()