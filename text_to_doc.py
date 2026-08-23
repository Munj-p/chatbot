import re
from langchain_text_splitters import MarkdownTextSplitter
from langchain_core.documents import Document

# Data Cleaning Functions

def merge_hyphenated_words(text):
    return re.sub(r"(\w)-\n(\w)", r"\1\2", text)

def fix_newlines(text):
    return re.sub(r"(?<!\n)\n(?!\n)", " ", text)

def remove_multiple_newlines(text):
    return re.sub(r"\n{2,}", "\n", text)

def clean_text(text):
    """
    Cleans the text by passing it through a list of cleaning functions.
    """
    cleaning_functions = [merge_hyphenated_words, fix_newlines, remove_multiple_newlines]
    for cleaning_function in cleaning_functions:
        text = cleaning_function(text)
    return text

def text_to_docs(text, metadata):
    """
    Converts text to a list of Document objects with metadata.
    """
    text_splitter = MarkdownTextSplitter(chunk_size=1000, chunk_overlap=150)
    chunks = text_splitter.split_text(text)
    return [Document(page_content=chunk, metadata=metadata) for chunk in chunks]

def get_doc_chunks(text, metadata):
    """
    Cleans the text and splits it into document chunks with associated metadata.
    """
    text = clean_text(text)
    return text_to_docs(text, metadata)
