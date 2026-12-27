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
    
config = Config()