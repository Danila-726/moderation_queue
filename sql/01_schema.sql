BEGIN;

CREATE SCHEMA moderation;

CREATE TABLE moderation.users (
    user_id bigint PRIMARY KEY,
    display_name text NOT NULL
);

CREATE TABLE moderation.publications (
    publication_id bigint PRIMARY KEY,
    author_id bigint NOT NULL REFERENCES moderation.users (user_id),
    title text NOT NULL,
    status text NOT NULL DEFAULT 'published',
    CHECK (status IN ('published', 'hidden'))
);

CREATE TABLE moderation.complaints (
    complaint_id bigint PRIMARY KEY,
    publication_id bigint NOT NULL
        REFERENCES moderation.publications (publication_id),
    reporter_id bigint NOT NULL REFERENCES moderation.users (user_id),
    category text NOT NULL,
    submitted_at timestamptz NOT NULL,
    CHECK (category IN ('spam', 'insult', 'personal_data', 'other'))
);

CREATE TABLE moderation.moderation_decisions (
    complaint_id bigint PRIMARY KEY
        REFERENCES moderation.complaints (complaint_id),
    moderator_id bigint NOT NULL REFERENCES moderation.users (user_id),
    action text NOT NULL,
    reason text NOT NULL CHECK (length(btrim(reason)) > 0),
    decided_at timestamptz NOT NULL,
    CHECK (action IN ('hide_publication', 'dismiss_complaint'))
);

COMMIT;