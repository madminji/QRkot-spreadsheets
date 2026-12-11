from datetime import datetime
from typing import List

from app.models.base import InvestmentBase


def close_if_full(obj: InvestmentBase) -> None:
    if obj.invested_amount == obj.full_amount:
        obj.fully_invested = True
        obj.close_date = datetime.now()


def invest(
        target: InvestmentBase,
        sources: List[InvestmentBase],
) -> InvestmentBase:
    for source in sources:
        to_invest = min(
            target.full_amount - target.invested_amount,
            source.full_amount - source.invested_amount,
        )
        target.invested_amount += to_invest
        source.invested_amount += to_invest
        close_if_full(source)
        close_if_full(target)
        if target.fully_invested:
            break
    return target