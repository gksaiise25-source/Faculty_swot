-- ====================================================================
-- SQL Migration to create faculty_swot table and grant permissions
-- Run this in your Supabase SQL Editor:
-- https://supabase.com/dashboard/project/wkbiexljraafokucttcn/sql
-- ====================================================================

CREATE TABLE IF NOT EXISTS public.faculty_swot (
    faculty_id TEXT PRIMARY KEY,
    contract_version TEXT,
    generated_at TIMESTAMPTZ,
    strengths JSONB DEFAULT '[]'::jsonb,
    weaknesses JSONB DEFAULT '[]'::jsonb,
    opportunities JSONB DEFAULT '[]'::jsonb,
    threats JSONB DEFAULT '[]'::jsonb,
    evidence JSONB DEFAULT '[]'::jsonb,
    data_quality_warnings JSONB DEFAULT '[]'::jsonb,
    analysis_note TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- 1. Grant table access to anon and authenticated roles
GRANT ALL ON TABLE public.faculty_swot TO anon;
GRANT ALL ON TABLE public.faculty_swot TO authenticated;
GRANT ALL ON TABLE public.faculty_swot TO service_role;

-- 2. Enable Row Level Security (RLS)
ALTER TABLE public.faculty_swot ENABLE ROW LEVEL SECURITY;

-- 3. Drop existing policies if any to prevent duplicates
DROP POLICY IF EXISTS "Allow public read access" ON public.faculty_swot;
DROP POLICY IF EXISTS "Allow public insert and update" ON public.faculty_swot;
DROP POLICY IF EXISTS "Allow all access" ON public.faculty_swot;

-- 4. Create wide-open policy for full operations
CREATE POLICY "Allow all access"
ON public.faculty_swot
FOR ALL
TO anon, authenticated, service_role
USING (true)
WITH CHECK (true);
