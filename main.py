import asyncio

from services.project_service import get_all_projects


async def main():
    projects = await get_all_projects()

    print("Creative Projects Manager")
    print("Список проектов:")

    if not projects:
        print("Проектов пока нет")
    else:
        for project in projects:
            print(project)


if __name__ == "__main__":
    asyncio.run(main())
