
"""PDF document management for FitFusion AI."""

from pathlib import Path
from uuid import uuid4
import os

from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter

from retrieval import get_vectorstore, save_vectorstore, index_lock
from functools import wraps

def locked(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        with index_lock:
            return fn(*args, **kwargs)
    return wrapper


BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"

RAW_DIR.mkdir(parents=True, exist_ok=True)


def _records(store):
    for doc_id in store.index_to_docstore_id.values():
        doc = store.docstore.search(doc_id)
        if hasattr(doc, 'metadata'):
            yield doc_id, doc.metadata


def _name(metadata):
    return metadata.get('document_name') or Path(metadata.get('source') or 'Unknown').name


@locked
def get_indexed_documents():
    counts = {}
    for _, metadata in _records(get_vectorstore()):
        name = _name(metadata)
        counts[name] = counts.get(name, 0) + 1
    return counts


def _ids(store, filename):
    return [i for i, m in _records(store) if _name(m).casefold() == filename.casefold()]


@locked
def get_document_ids(filename):
    return _ids(get_vectorstore(), filename)


@locked
def remove_document_from_index(filename):
    store = get_vectorstore()
    ids = _ids(store, filename)
    if ids:
        store.delete(ids=ids)
        save_vectorstore(store)
    return len(ids)


@locked
def add_or_replace_pdf(uploaded_file):
    """Add a new PDF or replace an existing indexed PDF."""

    filename = Path(uploaded_file.name).name

    if not filename or not filename.lower().endswith(".pdf"):
        raise ValueError("Only PDF files are supported.")

    file_bytes = uploaded_file.getvalue()

    if not file_bytes:
        raise ValueError("The uploaded PDF is empty.")

    file_path = RAW_DIR / filename
    temp_path = RAW_DIR / f"{uuid4().hex}_{filename}"

    new_ids = []

    try:
        # Save temporarily so the old PDF remains untouched
        temp_path.write_bytes(file_bytes)

        # Load PDF
        documents = PyPDFLoader(str(temp_path)).load()

        if not documents:
            raise ValueError("No readable text found in this PDF.")

        # Split PDF into chunks
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=800,
            chunk_overlap=150,
        )

        chunks = [
            chunk
            for chunk in splitter.split_documents(documents)
            if chunk.page_content.strip()
        ]

        if not chunks:
            raise ValueError(
                "No text chunks could be created from this PDF."
            )

        # Generate a unique document ID
        document_id = str(uuid4())

        # Update metadata
        for index, chunk in enumerate(chunks):
            chunk.metadata.update({
                "source": str(file_path.resolve()),
                "document_id": document_id,
                "document_name": filename,
                "file_type": "pdf",
                "chunk_id": index,
            })

        # Capture old document IDs before adding the new version
        vectorstore = get_vectorstore()
        old_ids = _ids(vectorstore, filename)

        # Generate unique IDs for new chunks
        new_ids = [str(uuid4()) for _ in chunks]

        # Add new chunks first
        vectorstore.add_documents(
            documents=chunks,
            ids=new_ids,
        )

        # Replace the original PDF file
        try:
            os.replace(temp_path, file_path)

        except OSError:
            vectorstore.delete(ids=new_ids)
            raise

        # Delete old indexed chunks only after successful addition
        if old_ids:
            vectorstore.delete(ids=old_ids)

        save_vectorstore(vectorstore)
        return len(chunks)

    finally:
        # Remove temporary file if it still exists
        if temp_path.exists():
            temp_path.unlink()


@locked
def delete_document(filename):
    """Delete a PDF and its indexed chunks."""

    filename = Path(filename).name

    if not filename.lower().endswith(".pdf"):
        raise ValueError("Only PDF files can be deleted.")

    file_path = RAW_DIR / filename

    # Remove indexed chunks
    removed = remove_document_from_index(filename)

    # Remove physical PDF
    if file_path.exists():
        file_path.unlink()

    return removed
