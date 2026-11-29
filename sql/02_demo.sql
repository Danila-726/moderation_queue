BEGIN;

INSERT INTO moderation.users (user_id, display_name)
VALUES
    (1, 'Автор'),
    (2, 'Заявитель А'),
    (3, 'Заявитель Б'),
    (4, 'Модератор');

INSERT INTO moderation.publications (publication_id, author_id, title)
VALUES
    (101, 1, 'Учебная публикация А'),
    (102, 1, 'Учебная публикация Б');

INSERT INTO moderation.complaints
    (complaint_id, publication_id, reporter_id, category, submitted_at)
VALUES
    (1001, 101, 2, 'spam',          '2026-11-29 09:00:00+03'),
    (1002, 102, 3, 'insult',        '2026-11-29 09:05:00+03'),
    (1003, 101, 3, 'personal_data', '2026-11-29 09:10:00+03');

-- 1. Необработанные жалобы в порядке поступления.
SELECT c.complaint_id, c.publication_id, c.category, c.submitted_at
FROM moderation.complaints AS c
WHERE NOT EXISTS (
    SELECT 1
    FROM moderation.moderation_decisions AS d
    WHERE d.complaint_id = c.complaint_id
)
ORDER BY c.submitted_at, c.complaint_id;

-- 2. Количество жалоб на каждую публикацию.
SELECT publication_id, count(*) AS complaint_count
FROM moderation.complaints
GROUP BY publication_id
ORDER BY publication_id;

-- 3. Модератор подтвердил нарушение по жалобе 1001.
WITH recorded_decision AS (
    INSERT INTO moderation.moderation_decisions
        (complaint_id, moderator_id, action, reason, decided_at)
    VALUES
        (1001, 4, 'hide_publication',
         'В учебном сценарии модератор подтвердил наличие спама.',
         '2026-11-29 09:20:00+03')
    RETURNING complaint_id, action
)
UPDATE moderation.publications AS p
SET status = 'hidden'
FROM moderation.complaints AS c
JOIN recorded_decision AS d ON d.complaint_id = c.complaint_id
WHERE p.publication_id = c.publication_id
  AND d.action = 'hide_publication';

SELECT d.complaint_id, d.action, p.publication_id, p.status
FROM moderation.moderation_decisions AS d
JOIN moderation.complaints AS c ON c.complaint_id = d.complaint_id
JOIN moderation.publications AS p ON p.publication_id = c.publication_id
WHERE d.complaint_id = 1001;

ROLLBACK;