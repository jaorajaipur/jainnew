-- ============================================================
-- Jain Campaign Tables v3
-- Matches actual public.jain_contacts schema (bigserial id)
-- Run this in Supabase SQL Editor
-- ============================================================

-- Campaigns table
create table if not exists public.jain_campaigns (
  id            uuid primary key default gen_random_uuid(),
  name          text not null,
  status        text default 'draft'
                  check (status in ('draft','active','paused','completed','archived')),
  channel       text check (channel in ('email','whatsapp','sms','multi')),
  segment_id    text,
  ai_prompt     text,
  message_template text,
  daily_limit   integer default 50,
  tone          text default 'warm',
  total_contacts integer default 0,
  starts_at     timestamptz,
  completed_at  timestamptz,
  created_at    timestamptz default now(),
  updated_at    timestamptz default now()
);

create index if not exists idx_jc_status  on public.jain_campaigns (status);
create index if not exists idx_jc_created on public.jain_campaigns (created_at desc);

-- Messages table
-- contact_id is text because jain_contacts.id is bigserial (integer)
create table if not exists public.jain_messages (
  id            uuid primary key default gen_random_uuid(),
  campaign_id   uuid references public.jain_campaigns(id) on delete cascade,
  contact_id    text not null,
  channel       text not null check (channel in ('email','whatsapp','sms')),
  subject       text,
  body          text,
  status        text default 'pending'
                  check (status in ('pending','queued','sent','delivered',
                                    'opened','replied','bounced','failed')),
  ai_model      text,
  sent_at       timestamptz,
  delivered_at  timestamptz,
  opened_at     timestamptz,
  replied_at    timestamptz,
  reply_body    text,
  error_msg     text,
  created_at    timestamptz default now()
);

create index if not exists idx_jm_campaign  on public.jain_messages (campaign_id);
create index if not exists idx_jm_contact   on public.jain_messages (contact_id);
create index if not exists idx_jm_status    on public.jain_messages (status);
create index if not exists idx_jm_channel   on public.jain_messages (channel);
create index if not exists idx_jm_replied   on public.jain_messages (replied_at)
  where replied_at is not null;

-- RLS policies (allow service role full access)
alter table public.jain_campaigns enable row level security;
alter table public.jain_messages  enable row level security;

drop policy if exists "service_all" on public.jain_campaigns;
drop policy if exists "service_all" on public.jain_messages;

create policy "service_all" on public.jain_campaigns for all using (true);
create policy "service_all" on public.jain_messages  for all using (true);
