-- SmartFlowAI-pro - Inicjalizacja bazy danych Supabase
-- RLS jest ZAWSZE wlaczony.
-- Uruchom ten skrypt w Supabase SQL Editor.

CREATE TABLE IF NOT EXISTS processes (
    id BIGSERIAL PRIMARY KEY,
    user_email TEXT NOT NULL,
    title TEXT NOT NULL,
    description TEXT NOT NULL,
    ai_analysis TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

ALTER TABLE processes ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Users manage own processes"
ON processes FOR ALL
USING (auth.email() = user_email)
WITH CHECK (auth.email() = user_email);

CREATE INDEX IF NOT EXISTS idx_processes_user_email ON processes (user_email);
