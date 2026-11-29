from collections import defaultdict
from collections.abc import Iterable
from dataclasses import dataclass
from datetime import datetime, timezone


CATEGORY_PRIORITY = {
    "personal_data": 1,
    "insult": 2,
    "spam": 3,
    "other": 3,
}

CATEGORY_LABEL = {
    "personal_data": "возможное раскрытие персональных данных",
    "insult": "возможное оскорбление",
    "spam": "возможный спам",
    "other": "другая причина",
}


@dataclass(frozen=True)
class Complaint:
    complaint_id: int
    publication_id: int
    reporter_id: int
    category: str
    submitted_at: datetime


@dataclass(frozen=True)
class ModerationCard:
    publication_id: int
    complaint_count: int
    priority: str
    first_submitted_at: datetime
    explanation: str


def prioritize_complaints(
    complaints: Iterable[Complaint],
) -> list[ModerationCard]:
    """Сформировать очередь карточек для модератора."""
    by_publication: dict[int, list[Complaint]] = defaultdict(list)

    for complaint in complaints:
        if complaint.category not in CATEGORY_PRIORITY:
            raise ValueError(f"Неизвестная категория: {complaint.category}")
        if complaint.submitted_at.utcoffset() is None:
            raise ValueError(
                f"У жалобы {complaint.complaint_id} время указано "
                "без часового пояса"
            )
        by_publication[complaint.publication_id].append(complaint)

    ranked_cards: list[tuple[int, ModerationCard]] = []

    for publication_id, group in by_publication.items():
        rank = min(CATEGORY_PRIORITY[item.category] for item in group)
        categories = sorted({
            item.category
            for item in group
            if CATEGORY_PRIORITY[item.category] == rank
        })
        reasons = ", ".join(CATEGORY_LABEL[category] for category in categories)
        first_submitted_at = min(
            item.submitted_at.astimezone(timezone.utc) for item in group
        )

        card = ModerationCard(
            publication_id=publication_id,
            complaint_count=len(group),
            priority=f"P{rank}",
            first_submitted_at=first_submitted_at,
            explanation=f"Категории, определившие приоритет: {reasons}.",
        )
        ranked_cards.append((rank, card))

    ranked_cards.sort(
        key=lambda item: (
            item[0],
            item[1].first_submitted_at,
            item[1].publication_id,
        )
    )
    return [card for _, card in ranked_cards]