-- =========================================================
-- Bucket de stockage des images de mèmes
-- =========================================================

-- `public = true` : lecture anonyme autorisée. C'est volontaire et nécessaire :
-- un lien partagé sur un réseau social doit être ouvrable sans compte.
-- La confidentialité de la galerie est assurée par la RLS sur public.memes,
-- pas par le bucket : sans la ligne en base, personne ne connaît le chemin du fichier.
insert into storage.buckets (id, name, public, file_size_limit, allowed_mime_types)
values (
  'memes',
  'memes',
  true,
  10485760, -- 10 Mo
  array['image/png', 'image/jpeg', 'image/webp', 'image/gif']
)
on conflict (id) do nothing;

-- Lecture de la table des objets : indispensable pour supprimer.
-- Sans elle, storage.remove() ne retrouve pas l'objet et le fichier reste
-- orphelin dans le bucket alors que la ligne a disparu de public.memes.
-- Le fait que le bucket soit public ne rend lisible que l'URL directe,
-- pas la table storage.objects.
create policy "memes_storage_select_own_folder"
  on storage.objects for select
  to authenticated
  using (
    bucket_id = 'memes'
    and (storage.foldername(name))[1] = auth.uid()::text
  );

-- Écriture : uniquement dans son propre dossier {user_id}/...
create policy "memes_storage_insert_own_folder"
  on storage.objects for insert
  to authenticated
  with check (
    bucket_id = 'memes'
    and (storage.foldername(name))[1] = auth.uid()::text
  );

create policy "memes_storage_update_own_folder"
  on storage.objects for update
  to authenticated
  using (
    bucket_id = 'memes'
    and (storage.foldername(name))[1] = auth.uid()::text
  );

create policy "memes_storage_delete_own_folder"
  on storage.objects for delete
  to authenticated
  using (
    bucket_id = 'memes'
    and (storage.foldername(name))[1] = auth.uid()::text
  );
