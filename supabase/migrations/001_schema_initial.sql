-- =========================================================
-- Générateur de mèmes — schéma initial
-- À exécuter dans l'éditeur SQL de Supabase (SQL Editor > New query).
-- =========================================================

-- ---------- Table profiles ----------
create table public.profiles (
  id          uuid primary key references auth.users(id) on delete cascade,
  pseudo      text not null default 'Créateur',
  created_at  timestamptz not null default now()
);

comment on table public.profiles is
  'Profil public d''un utilisateur. Créé automatiquement à l''inscription par le trigger on_auth_user_created.';

alter table public.profiles enable row level security;

create policy "profiles_select_own"
  on public.profiles for select
  using (auth.uid() = id);

create policy "profiles_update_own"
  on public.profiles for update
  using (auth.uid() = id)
  with check (auth.uid() = id);

-- ---------- Table memes ----------
create table public.memes (
  id          uuid primary key default gen_random_uuid(),
  user_id     uuid not null references auth.users(id) on delete cascade,
  titre       text not null default 'Mème sans titre',
  image_path  text not null,
  texte_haut  text not null default '',
  texte_bas   text not null default '',
  police      text not null default 'Impact',
  couleur     text not null default '#FFFFFF',
  taille      integer not null default 36 check (taille between 10 and 200),
  created_at  timestamptz not null default now()
);

comment on column public.memes.image_path is
  'Chemin dans le bucket Storage « memes », de la forme {user_id}/{uuid}.png. Jamais une URL complète : l''URL se reconstruit côté client, ce qui permet de changer de domaine de stockage sans migrer les données.';

create index memes_user_id_created_at_idx
  on public.memes (user_id, created_at desc);

alter table public.memes enable row level security;

-- Chaque utilisateur ne voit, ne crée et ne supprime que ses propres mèmes.
create policy "memes_select_own"
  on public.memes for select
  using (auth.uid() = user_id);

create policy "memes_insert_own"
  on public.memes for insert
  with check (auth.uid() = user_id);

create policy "memes_update_own"
  on public.memes for update
  using (auth.uid() = user_id)
  with check (auth.uid() = user_id);

create policy "memes_delete_own"
  on public.memes for delete
  using (auth.uid() = user_id);

-- ---------- Création automatique du profil ----------
create or replace function public.handle_new_user()
returns trigger
language plpgsql
security definer
set search_path = ''
as $$
begin
  insert into public.profiles (id, pseudo)
  values (
    new.id,
    coalesce(new.raw_user_meta_data->>'pseudo', split_part(new.email, '@', 1))
  );
  return new;
end;
$$;

create trigger on_auth_user_created
  after insert on auth.users
  for each row execute function public.handle_new_user();
