-- Migration: Add budget lock fields to categories table
-- Run this SQL directly in your PostgreSQL database

-- Add is_budget_locked column (default False)
ALTER TABLE categories 
ADD COLUMN IF NOT EXISTS is_budget_locked BOOLEAN DEFAULT FALSE NOT NULL;

-- Add budget_locked_at column (nullable timestamp)
ALTER TABLE categories 
ADD COLUMN IF NOT EXISTS budget_locked_at TIMESTAMP;

-- Verify columns were added
SELECT column_name, data_type, is_nullable, column_default
FROM information_schema.columns
WHERE table_name = 'categories'
AND column_name IN ('is_budget_locked', 'budget_locked_at');
