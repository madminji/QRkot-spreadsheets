# ...app/api/endpoints/yandex.py
from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_async_session
from app.core.yandex_client import get_yandex_client, YandexDiskClient
from app.core.user import current_superuser
from app.crud.charity_project import charity_project_crud
from app.services.yandex_api import create_simple_report

router = APIRouter()


@router.post(
    '/',
    response_model=str,
    dependencies=[Depends(current_superuser)],
    summary='Создать отчёт по закрытым проектам на Яндекс Диске',
    description=(
            'Формирует отчёт по закрытым проектам, отсортированным '
            'по скорости сбора средств, сохраняет его на Яндекс Диске '
            'и возвращает публичную ссылку. Только для суперпользователей.'
    ),
)
async def get_report(
        session: AsyncSession = Depends(get_async_session),
        yandex_client: YandexDiskClient = Depends(get_yandex_client)
) -> str:
    projects = await charity_project_crud.get_projects_by_completion_rate(
        session
    )

    if not projects:
        raise HTTPException(
            status_code=404,
            detail='Нет закрытых проектов для формирования отчёта',
        )

    try:
        public_url = await create_simple_report(projects, yandex_client)
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Ошибка при создании отчёта: {str(e)}"
        )
    return public_url
