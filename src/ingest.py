"""Initial document ingestion for FitFusion AI."""

from pathlib import Path
import uuid

from langchain_community.document_loaders import (
    PyPDFLoader,
    TextLoader
)

from langchain_text_splitters import (
    RecursiveCharacterTextSplitter
)

from langchain_community.vectorstores import FAISS
from retrieval import embeddings, save_vectorstore, VECTOR_DIR


# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data" / "raw"




def load_documents():

    documents = []

    if not DATA_DIR.exists():

        raise FileNotFoundError(
            f"Data folder not found: {DATA_DIR}"
        )

    # Load PDF files
    for pdf_file in DATA_DIR.glob("*.pdf"):

        print(f"Loading PDF: {pdf_file.name}")

        try:

            loader = PyPDFLoader(
                str(pdf_file)
            )

            loaded = loader.load()

            for document in loaded:

                document.metadata.update({
                    "document_name": pdf_file.name,
                    "file_type": "pdf"
                })

            documents.extend(loaded)

        except Exception as error:

            print(
                f"Could not load {pdf_file.name}: {error}"
            )

    # Load TXT files
    for text_file in DATA_DIR.glob("*.txt"):

        print(f"Loading text file: {text_file.name}")

        try:

            loader = TextLoader(
                str(text_file),
                encoding="utf-8"
            )

            loaded = loader.load()

            for document in loaded:

                document.metadata.update({
                    "document_name": text_file.name,
                    "file_type": "txt"
                })

            documents.extend(loaded)

        except Exception as error:

            print(
                f"Could not load {text_file.name}: {error}"
            )

    if not documents:

        raise ValueError(
            "No readable documents found in data/raw."
        )

    print(
        f"\nTotal documents/pages loaded: {len(documents)}"
    )

    return documents


def split_documents(documents):

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=800,
        chunk_overlap=150
    )

    chunks = splitter.split_documents(
        documents
    )

    chunks = [
        chunk
        for chunk in chunks
        if chunk.page_content.strip()
    ]

    if not chunks:

        raise ValueError(
            "No text chunks created."
        )

    print(
        f"Total chunks created: {len(chunks)}"
    )

    return chunks


def create_vectorstore(chunks):

    print("Generating Sentence Transformers embeddings...")
    ids = [str(uuid.uuid4()) for _ in chunks]
    vectorstore = FAISS.from_documents(chunks, embeddings, ids=ids)
    save_vectorstore(vectorstore)
    print(f"FAISS index saved to {VECTOR_DIR}")
    return vectorstore


def main():

    print(
        "Starting FitFusion AI document ingestion...\n"
    )

    documents = load_documents()

    chunks = split_documents(
        documents
    )

    create_vectorstore(
        chunks
    )

    print(
        "\nIngestion completed successfully!"
    )


if __name__ == "__main__":

    main()