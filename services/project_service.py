import asyncio

from repositories import project_repository


async def get_all_projects():
    return await asyncio.to_thread(
        project_repository.get_all_projects
    )


async def get_project_by_id(project_id):
    return await asyncio.to_thread(
        project_repository.get_project_by_id,
        project_id
    )


async def create_project(project_id, title, category_id,
                         status, description=None,
                         start_date=None, deadline=None):

    if not title.strip():
        raise ValueError("Название проекта не может быть пустым")

    return await asyncio.to_thread(
        project_repository.create_project,
        project_id, title, category_id,
        status, description, start_date, deadline
    )


async def update_project(project_id, title, category_id,
                         status, description=None,
                         start_date=None, deadline=None):

    if not title.strip():
        raise ValueError("Название проекта не может быть пустым")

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
