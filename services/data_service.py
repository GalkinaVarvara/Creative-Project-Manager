import asyncio

from repositories import category_repository
from repositories import material_repository
from repositories import stage_repository
from repositories import note_repository


async def get_categories():
    return await asyncio.to_thread(
        category_repository.get_all_categories
    )


async def get_materials():
    return await asyncio.to_thread(
        material_repository.get_all_materials
    )


async def get_project_details(project_id):
    materials, stages, notes = await asyncio.gather(
        asyncio.to_thread(
            material_repository.get_project_materials,
            project_id
        ),
        asyncio.to_thread(
            stage_repository.get_project_stages,
            project_id
        ),
        asyncio.to_thread(
            note_repository.get_project_notes,
            project_id
        )
    )

    return {
        "materials": materials,
        "stages": stages,
        "notes": notes
    }


async def run_operation(operation, *args, **kwargs):
    return await asyncio.to_thread(
        operation, *args, **kwargs
    )
