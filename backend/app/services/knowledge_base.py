from pathlib import Path

import faiss
import numpy as np

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from sentence_transformers import SentenceTransformer


class KnowledgeBase:
    """
    Responsável pelo carregamento, processamento,
    vetorização e busca dos documentos corporativos.
    """

    MODEL_NAME = "sentence-transformers/" "paraphrase-multilingual-MiniLM-L12-v2"

    CHUNK_SIZE = 450
    CHUNK_OVERLAP = 70
    DEFAULT_TOP_K = 5

    CATEGORIES = {
        "01_abertura_chamados.txt": "Suporte Técnico",
        "02_acesso_servidores.txt": "Infraestrutura",
        "03_incidentes_producao.txt": "Infraestrutura e Suporte",
        "04_desenvolvimento_software.txt": "Desenvolvimento",
        "05_politica_seguranca.txt": "Segurança da Informação",
    }

    def __init__(self, device: str = "cpu"):
        """
        Inicializa os caminhos e estruturas da base.
        """

        project_root = Path(__file__).resolve().parents[3]

        self.documents_dir = project_root / "data" / "documentos"

        self.device = device

        self.documents: list[Document] = []
        self.chunks: list[Document] = []

        self.embedding_model = None
        self.embeddings = None
        self.index = None

    def load_documents(self) -> list[Document]:
        """
        Carrega todos os documentos TXT da base.
        """

        if not self.documents_dir.exists():
            raise FileNotFoundError(f"Pasta não encontrada: {self.documents_dir}")

        files = sorted(self.documents_dir.glob("*.txt"))

        if not files:
            raise FileNotFoundError("Nenhum documento TXT encontrado.")

        documents = []

        for file_path in files:

            content = file_path.read_text(encoding="utf-8").strip()

            if not content:
                continue

            document = Document(
                page_content=content,
                metadata={
                    "source": file_path.name,
                    "categoria": self.CATEGORIES.get(
                        file_path.name, "Não categorizado"
                    ),
                },
            )

            documents.append(document)

        if not documents:
            raise ValueError("Não foi possível carregar documentos válidos.")

        self.documents = documents

        return self.documents

    def build_index(self) -> dict:
        """
        Divide os documentos, gera embeddings
        e constrói o índice FAISS.
        """

        if not self.documents:
            self.load_documents()

        # Divisão dos documentos
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=self.CHUNK_SIZE,
            chunk_overlap=self.CHUNK_OVERLAP,
            add_start_index=True,
        )

        self.chunks = splitter.split_documents(self.documents)

        if not self.chunks:
            raise ValueError("Nenhum chunk foi produzido.")

        # Carregamento do modelo de embeddings
        self.embedding_model = SentenceTransformer(self.MODEL_NAME, device=self.device)

        # Verificação do limite de tokens
        token_lengths = [
            len(
                self.embedding_model.tokenizer(
                    chunk.page_content, add_special_tokens=True, truncation=False
                )["input_ids"]
            )
            for chunk in self.chunks
        ]

        max_tokens = max(token_lengths)
        token_limit = self.embedding_model.max_seq_length

        if max_tokens > token_limit:
            raise ValueError(
                f"Chunk excedeu o limite: " f"{max_tokens}/{token_limit} tokens."
            )

        # Geração dos embeddings
        texts = [chunk.page_content for chunk in self.chunks]

        self.embeddings = self.embedding_model.encode(
            texts,
            convert_to_numpy=True,
            normalize_embeddings=True,
            show_progress_bar=True,
        )

        # Formato exigido pelo FAISS
        self.embeddings = np.ascontiguousarray(self.embeddings, dtype=np.float32)

        # Construção do índice vetorial
        dimensions = self.embeddings.shape[1]

        self.index = faiss.IndexFlatIP(dimensions)

        self.index.add(self.embeddings)

        return {
            "documents": len(self.documents),
            "chunks": len(self.chunks),
            "dimensions": dimensions,
            "vectors": self.index.ntotal,
            "model": self.MODEL_NAME,
            "device": self.device,
            "max_chunk_tokens": max_tokens,
            "token_limit": token_limit,
        }

    def search(self, query: str, top_k: int = DEFAULT_TOP_K) -> list[dict]:
        """
        Recupera os chunks mais semelhantes
        semanticamente à pergunta.
        """

        if self.index is None or self.embedding_model is None:
            raise RuntimeError("O índice ainda não foi construído.")

        if not query or not query.strip():
            raise ValueError("A pergunta não pode estar vazia.")

        if top_k < 1:
            raise ValueError("top_k precisa ser maior que zero.")

        # Vetor da pergunta
        query_embedding = self.embedding_model.encode(
            [query.strip()], convert_to_numpy=True, normalize_embeddings=True
        )

        query_embedding = np.ascontiguousarray(query_embedding, dtype=np.float32)

        # Busca no FAISS
        k = min(top_k, self.index.ntotal)

        scores, indices = self.index.search(query_embedding, k)

        results = []

        for score, position in zip(scores[0], indices[0]):

            if position < 0:
                continue

            chunk = self.chunks[int(position)]

            results.append(
                {
                    "similaridade": float(score),
                    "documento": chunk.metadata["source"],
                    "categoria": chunk.metadata["categoria"],
                    "posicao": chunk.metadata.get("start_index"),
                    "conteudo": chunk.page_content,
                }
            )

        return results
