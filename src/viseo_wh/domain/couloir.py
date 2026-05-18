import logging
import string
from dataclasses import dataclass

logger = logging.getLogger(__name__)


def set_next_letter(letter: str | None) -> str:
    if not letter:
        logger.info("Aucun couloir existant, départ avec 'A'")
        return "A"

    n = 0
    for c in letter:
        n = n * 26 + (ord(c) - ord('A') + 1)

    n += 1

    result = []
    while n > 0:
        n -= 1
        result.append(chr(ord('A') + (n % 26)))
        n //= 26

    next_letter = ''.join(reversed(result))
    logger.info("Prochaine lettre : %s -> %s", letter, next_letter)
    return next_letter


@dataclass(frozen=True)
class CouloirDTO:
    num_couloir: str
    nom_couloir: str
    id_depot: int | None
    num_depot: str
