create extension if not exists vector with schema extensions;
create table if not exists public.documents (
  id text primary key, title text not null, source text not null, category text not null,
  content text not null, metadata jsonb default '{}', embedding extensions.vector(768) not null
);
create index if not exists documents_embedding_idx on public.documents
  using hnsw (embedding extensions.vector_cosine_ops);
alter table public.documents enable row level security;
grant select, insert, update on public.documents to service_role;

create or replace function public.match_documents(query_embedding extensions.vector(768), match_count int, match_threshold float)
returns jsonb language sql stable set search_path = public, extensions as $$
  select jsonb_build_object('matches', coalesce(jsonb_agg(t), '[]'::jsonb)) from (
    select source, category, content, 1 - (embedding <=> query_embedding) as similarity
    from documents
    where 1 - (embedding <=> query_embedding) >= match_threshold
    order by embedding <=> query_embedding limit match_count
  ) t;
$$;
revoke execute on function public.match_documents from public, anon, authenticated;
grant execute on function public.match_documents to service_role;
