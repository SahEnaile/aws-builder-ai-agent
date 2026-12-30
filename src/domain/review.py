from dataclasses import dataclass
from enum import Enum


class ReviewStatus(Enum):
    PENDING = 'pending'
    REVIEWED = 'reviewed'
    SKIPPED = 'skipped'
    FAILED = 'failed'

    @property
    def is_final(self):
        return self in (ReviewStatus.REVIEWED, ReviewStatus.SKIPPED)


@dataclass(frozen=True)
class ReviewRecord:
    status: ReviewStatus = ReviewStatus.PENDING
    updated_at: str = ''
