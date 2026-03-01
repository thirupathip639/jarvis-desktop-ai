import os
import json
import numpy as np
from pypdf import PdfReader
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

DATA_FILE = "rag_data.json"

class RAGModule:
    def __init__(self, docs_folder="documents"):
        self.docs_folder = docs_folder
        os.makedirs(docs_folder, exist_ok=True)
        self.model = SentenceTransformer("all-MiniLM-L6-v2")
        self.chunks = []
        self.embeddings = []
        self.sources = []
        self._load()

    def _load(self):
        if os.path.exists(DATA_FILE):
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            self.chunks = data.get("chunks", [])
            self.sources = data.get("sources", [])
            emb = data.get("embeddings", [])
            self.embeddings = np.array(emb) if emb else np.array([])

    def _save(self):
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump({
                "chunks": self.chunks,
                "sources": self.sources,
                "embeddings": self.embeddings.tolist() if len(self.embeddings) > 0 else []
            }, f)

    def _read_file(self, filepath):
        if filepath.endswith(".pdf"):
            reader = PdfReader(filepath)
            return "\n".join(p.extract_text() for p in reader.pages if p.extract_text())
        else:
            with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
                return f.read()

    def _chunk_text(self, text, chunk_size=500, overlap=50):
        words = text.split()
        chunks = []
        for i in range(0, len(words), chunk_size - overlap):
            chunk = " ".join(words[i:i + chunk_size])
            if chunk:
                chunks.append(chunk)
        return chunks

    def index_documents(self):
        files = [f for f in os.listdir(self.docs_folder)
                 if f.endswith((".txt", ".pdf", ".md"))]
        if not files:
            return "No documents found in the documents/ folder, sir."
        all_chunks = []
        all_sources = []
        for filename in files:
            filepath = os.path.join(self.docs_folder, filename)
            text = self._read_file(filepath)
            chunks = self._chunk_text(text)
            all_chunks.extend(chunks)
            all_sources.extend([filename] * len(chunks))
        embeddings = self.model.encode(all_chunks, show_progress_bar=False)
        self.chunks = all_chunks
        self.sources = all_sources
        self.embeddings = embeddings
        self._save()
        return f"Indexed {len(all_chunks)} chunks from {len(files)} documents, sir."

    def query(self, question, n_results=3):
        if len(self.chunks) == 0:
            return "No documents indexed yet, sir. Please add files to the documents/ folder first."
        q_embedding = self.model.encode([question])
        scores = cosine_similarity(q_embedding, self.embeddings)[0]
        top_indices = np.argsort(scores)[::-1][:n_results]
        context = "\n\n".join(self.chunks[i] for i in top_indices)
        sources = list(set(self.sources[i] for i in top_indices))
        return {"context": context, "sources": sources}