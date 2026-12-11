from typing import Annotated, List

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_async_session
from app.core.user import current_superuser, current_user
from app.crud.charity_project import charity_project_crud
from app.crud.donation import donation_crud
from app.models import User
from app.schemas.donation import (
    DonationCreate,
    DonationDB,
    DonationFullInfoDB,
)
from app.services.investment import invest

router = APIRouter()
SessionDep = Annotated[AsyncSession, Depends(get_async_session)]


@router.get(
    '/',
    response_model=List[DonationFullInfoDB],
    dependencies=[Depends(current_superuser)],
    summary='Список пожертвований',
    response_description='Список всех пожертвований.',
)
async def get_all_donations(
        session: SessionDep,
):
    all_donations = await donation_crud.get_multi(session)
    return all_donations


@router.post(
    '/',
    response_model=DonationDB,
    response_model_exclude_none=True,
    summary='Сделать пожертвование',
    response_description='Созданное пожертвование.',
)
async def create_donation(
        donation: DonationCreate,
        session: SessionDep,
        user: Annotated[User, Depends(current_user)]
):
    projects = await charity_project_crud.get_not_fully_invested(session)
    new_donation = await donation_crud.create(
        donation, session, commit=False, user=user, invested_amount=0,
    )
    invest(new_donation, projects)

    await session.commit()
    await session.refresh(new_donation)
    return new_donation


@router.get(
    '/my',
    response_model=list[DonationDB],
    summary='Мои пожертвования',
    response_description='Список пожертвований пользователя.',
)
async def get_my_donations(
        session: SessionDep,
        user: Annotated[User, Depends(current_user)],
):
    donations = await donation_crud.get_by_user(
        session=session, user=user
    )
    return donations
