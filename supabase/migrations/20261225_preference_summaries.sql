create table if not exists public.preference_summaries (
  id uuid primary key default gen_random_uuid(),
  user_id text not null,
  summary text not null check (char_length(summary) between 1 and 2000),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

alter table public.preference_summaries enable row level security;

-- MVP account/RLS policy placeholders: configure identity claim mapping before use.
-- Do not enable these policies until authentication and user_id ownership are implemented.
