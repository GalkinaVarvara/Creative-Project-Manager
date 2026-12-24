import asyncio

from repositories import project_repository
from repositories import material_repository
from repositories import stage_repository


async def get_all_projects():
    return await asyncio.to_thread(
        project_repository.get_all_projects
    )


async def get_project_by_id(project_id):
    return await asyncio.to_thread(
        project_repository.get_project_by_id,
        project_id
    )


async def create_project(title, category_id, status,
                         description=None,
                         start_date=None, deadline=None):

    if not title.strip():
        raise ValueError("Введите название проекта")

    if start_date and deadline and deadline < start_date:
        raise ValueError("Некорректный срок завершения")

    return await asyncio.to_thread(
        project_repository.create_project,
        title, category_id, status,
        description, start_date, deadline
    )


async def update_project(project_id, title, category_id,
                         status, description=None,
                         start_date=None, deadline=None):

    if not title.strip():
        raise ValueError("Введите название проекта")

    if start_date and deadline and deadline < start_date:
        raise ValueError("Некорректный срок завершения")

    return await asyncio.to_thread(
        project_repository.update_project,
        project_id, title, category_id,
        status, description, start_date, deadline
    )


async def delete_project(project_id):
    return await asyncio.to_thread(
        project_repository.delete_project,
        project_id
    )


async def get_project_statistics(project_id):
    cost, progress = await asyncio.gather(
        asyncio.to_thread(
            material_repository.get_project_cost,
            project_id
        ),
        asyncio.to_thread(
            stage_repository.get_project_progress,
            project_id
        )
    )

    return {
        "cost": cost,
        "progress": progress
    }
