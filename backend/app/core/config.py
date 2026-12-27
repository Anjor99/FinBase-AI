from pathlib import Path

class Config:
    DOCUMENT_DOMAINS = {
        "sample_1.pdf": "fixed_deposits",
        "sample_2.pdf": "payments",
        "sample_3.pdf": "credit_cards",
        "sample_4.pdf": "savings_accounts",
        "sample_5.pdf": "personal_loans",
        "sample_6.pdf": "kyc_security",
    }
    
    CHUNK = {
        "SIZE": 1000,
        "OVERLAP": 150,
    }
    
    EMBEDDING_MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
    CHROMA = {
        "PERSIST_DIRECTORY": "storage/chroma",
        "COLLECTION_NAME": "finbase_knowledge"
    }
    
    DATA_DIR = Path(__file__).resolve().parents[2] / "data"
    
config = Config()