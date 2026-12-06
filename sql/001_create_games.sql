-- One current snapshot per Epic offer. Repeated giveaways update this row;
-- this table does not retain promotion history.
CREATE TABLE IF NOT EXISTS public.games (
    epic_id        TEXT PRIMARY KEY CHECK (btrim(epic_id) <> ''),
    name           TEXT NOT NULL,
    description    TEXT NOT NULL DEFAULT '',
    url            TEXT NOT NULL,
    image_url      TEXT,
    start_date     TIMESTAMPTZ,
    end_date       TIMESTAMPTZ,
    -- The parser currently returns a formatted price, e.g. '$17.99'.
    original_price TEXT,
    created_at     TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    -- Future UPSERT statements must explicitly set updated_at = NOW().
    updated_at     TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);
