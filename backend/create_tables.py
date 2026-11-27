from app.db.base import Base
from app.db.database import engine
from app.models.document_chunk import DocumentChunk

Base.metadata.create_all(bind=engine)

print("Database tables created successfully!")