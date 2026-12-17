class TextChunker:
    """
    Section-aware text chunker for the RAG knowledge base.

    The knowledge document contains clearly defined
    career sections. Each section is kept as a
    meaningful retrieval unit.
    """

    def split_text(self, text):
        """
        Split the document using major section headings.
        """

        if not text or not text.strip():
            return []

        lines = text.splitlines()

        chunks = []
        current_chunk = []

        section_headings = {
            "MACHINE LEARNING ENGINEER",
            "DATA SCIENTIST",
            "COMPUTER VISION / AI",
            "MLOPS",
            "SOFTWARE ENGINEERING FOR AI"
        }

        for line in lines:

            line = line.strip()

            if not line:
                continue

            if line in section_headings:

                if current_chunk:
                    chunks.append(
                        "\n".join(current_chunk).strip()
                    )

                current_chunk = [line]

            elif current_chunk:

                current_chunk.append(line)

        if current_chunk:
            chunks.append(
                "\n".join(current_chunk).strip()
            )

        return chunks


text_chunker = TextChunker()