from idlelib.calltip_w import CHECKHIDE_SEQUENCES
from typing import Any, Dict, List, Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.crud.base import CRUDBase
from app.models.charity_project import CharityProject


class CRUDCharityProject(CRUDBase):
    async def get_project_id_by_name(
            self,
            name: str,
            session: AsyncSession,
    ) -> Optional[int]:
        db_project_id = await session.execute(
            select(CharityProject.id).where(
                CharityProject.name == name
            )
        )
        db_project_id = db_project_id.scalars().first()
        return db_project_id

    async def get_projects_by_completion_rate(
            self,
            session: AsyncSession,
    ) -> List[Dict[str, Any]]:
        result = await session.execute(
            select(CharityProject.name,
                   CharityProject.description,
                   CharityProject.create_date,
                   CharityProject.close_date,
                   ).where(CharityProject.fully_invested.is_(True))
        )
        projects = []
        for project in result.all():
            projects.append({
                'name': project.name,
                'description': project.description,
                'time': project.close_date - project.create_date,
            })
        return sorted(projects, key=lambda project: project['time'])



charity_project_crud = CRUDCharityProject(CharityProject)
