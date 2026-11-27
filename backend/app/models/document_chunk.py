from app.db.base import Base
from sqlalchemy import Column, Integer, String, Text
from pgvector.sqlalchemy import Vector




class DocumentChunk(Base):
    __tablename__ = "document_chunks"

    id = Column(Integer, primary_key=True, index=True)

    document_name = Column(String(255), nullable=False)

    page_number = Column(Integer, nullable=False)

    chunk_index = Column(Integer, nullable=False)

    content = Column(Text, nullable=False)

    embedding = Column(Vector(768), nullable=False)