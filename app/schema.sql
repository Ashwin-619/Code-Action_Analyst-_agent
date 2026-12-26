CREATE TABLE IF NOT EXISTS datasets (
    id UUID PRIMARY KEY,
    name TEXT NOT NULL,
    file_path TEXT NOT NULL,
    columns_json JSONB NOT NULL,
    row_count INT NOT NULL,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS analysis_runs (
    id UUID PRIMARY KEY,
    dataset_id UUID REFERENCES datasets(id),
    question TEXT NOT NULL,
    generated_code TEXT,
    raw_answer JSONB,
    verified BOOLEAN NOT NULL,
    verifier_errors JSONB DEFAULT '[]'::jsonb,
    steps_taken INT,
    latency_ms INT,
    status TEXT NOT NULL,
    created_at TIMESTAMPTZ DEFAULT NOW()
);
