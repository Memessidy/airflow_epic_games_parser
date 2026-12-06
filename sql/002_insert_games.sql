INSERT INTO public.games
(epic_id, name, description, url, image_url,
 start_date, end_date, original_price)
VALUES (%s, %s, %s, %s, %s, %s, %s, %s) ON CONFLICT (epic_id) DO
UPDATE SET
    name = EXCLUDED.name,
    description = EXCLUDED.description,
    url = EXCLUDED.url,
    image_url = EXCLUDED.image_url,
    start_date = EXCLUDED.start_date,
    end_date = EXCLUDED.end_date,
    original_price = EXCLUDED.original_price,
    updated_at = CURRENT_TIMESTAMP