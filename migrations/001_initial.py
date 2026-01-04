from yoyo import step

steps = [
    step("""
        -- Enable UUID Extension
        CREATE EXTENSION IF NOT EXISTS "pgcrypto";
        
        CREATE TABLE monitors (
            id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
            name VARCHAR(255) NOT NULL,
            url VARCHAR(500) NOT NULL,
            interval INTEGER DEFAULT 60,
            is_active BOOLEAN DEFAULT TRUE,
            last_status INTEGER,
            last_checked TIMESTAMP WITH TIME ZONE,
            created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
        );
        
        CREATE INDEX idx_monitors_is_active ON monitors(is_active);
    """),
]
