from enum import Enum

NAME_MIN_LENGTH = 5
NAME_MAX_LENGTH = 100
DESCRIPTION_MIN_LENGTH = 10
MIN_AMOUNT = 0


class Tag(str, Enum):
    CHARITY_PROJECTS = 'Целевые проекты'
    DONATIONS = 'Пожертвования'
