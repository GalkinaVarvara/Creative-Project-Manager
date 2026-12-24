import asyncio

from services import project_service
from services import data_service


async def main():
    print("Creative Projects Manager")

    projects, categories, materials = await asyncio.gather(
        project_service.get_all_projects(),
        data_service.get_categories(),
        data_service.get_materials()
    )

    print("Проекты:", projects)
    print("Категории:", categories)
    print("Материалы:", materials)

    if projects:
        project_id = projects[0][0]

        details = await data_service.get_project_details(
            project_id
        )

        statistics = await project_service.get_project_statistics(
            project_id
        )

        print("Данные проекта:", details)
        print("Статистика:", statistics)


if __name__ == "__main__":
    asyncio.run(main())
