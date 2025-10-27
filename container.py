import os
from punq import Container
from motor.motor_asyncio import AsyncIOMotorClient

# Repositories
from repositories.task_repository import TaskRepository
from repositories.category_repository import CategoryRepository
from repositories.tag_repository import TagRepository
from repositories.task_category_repository import TaskCategoryRepository
from repositories.task_tag_repository import TaskTagRepository
from repositories.user_repository import UserRepository

# Use Cases
from use_cases.create_task import CreateTaskUseCase
from use_cases.list_tasks import ListTasksUseCase
from use_cases.update_task_status import UpdateTaskStatusUseCase
from use_cases.delete_task import DeleteTaskUseCase
from use_cases.create_category import CreateCategoryUseCase
from use_cases.create_tag import CreateTagUseCase
from use_cases.search_tasks import SearchTasksUseCase
from use_cases.signup_usecase import SignupUseCase
from use_cases.verify_signup_otp import VerifySignupOTPUseCase
from use_cases.login_usecase import LoginUseCase
from use_cases.logout_usecase import LogoutUseCase  # ✅ Added

# Background Worker
from background.overdue_worker import OverdueWorker

# MongoDB configuration
MONGODB_URI = os.getenv("MONGODB_URI", "mongodb://localhost:27017")
DB_NAME = os.getenv("DB_NAME", "taskboard")


def create_container():
    container = Container()

    # --- MongoDB setup ---
    client = AsyncIOMotorClient(MONGODB_URI)
    db = client[DB_NAME]

    # --- Repository registrations ---
    container.register(TaskRepository, factory=lambda: TaskRepository(db))
    container.register(CategoryRepository, factory=lambda: CategoryRepository(db))
    container.register(TagRepository, factory=lambda: TagRepository(db))
    container.register(TaskCategoryRepository, factory=lambda: TaskCategoryRepository(db))
    container.register(TaskTagRepository, factory=lambda: TaskTagRepository(db))
    container.register(UserRepository, factory=lambda: UserRepository(db))

    # --- Use Case registrations ---
    container.register(
        CreateTaskUseCase,
        factory=lambda: CreateTaskUseCase(
            container.resolve(TaskRepository),
            container.resolve(TaskCategoryRepository),
            container.resolve(TaskTagRepository)
        )
    )

    container.register(
        ListTasksUseCase,
        factory=lambda: ListTasksUseCase(
            container.resolve(TaskRepository),
            container.resolve(TaskCategoryRepository),
            container.resolve(TaskTagRepository)
        )
    )

    container.register(
        UpdateTaskStatusUseCase,
        factory=lambda: UpdateTaskStatusUseCase(container.resolve(TaskRepository))
    )

    container.register(
        DeleteTaskUseCase,
        factory=lambda: DeleteTaskUseCase(container.resolve(TaskRepository))
    )

    container.register(
        CreateCategoryUseCase,
        factory=lambda: CreateCategoryUseCase(container.resolve(CategoryRepository))
    )

    container.register(
        CreateTagUseCase,
        factory=lambda: CreateTagUseCase(container.resolve(TagRepository))
    )

    container.register(
        SearchTasksUseCase,
        factory=lambda: SearchTasksUseCase(container.resolve(TaskRepository))
    )

    # --- User-related Use Cases ---
    container.register(
        SignupUseCase,
        factory=lambda: SignupUseCase(container.resolve(UserRepository))
    )
    container.register(
        VerifySignupOTPUseCase,
        factory=lambda: VerifySignupOTPUseCase(container.resolve(UserRepository))
    )
    container.register(
        LoginUseCase,
        factory=lambda: LoginUseCase(container.resolve(UserRepository))
    )
    container.register(
        LogoutUseCase,
        factory=lambda: LogoutUseCase(container.resolve(UserRepository))  # ✅ Added
    )

    # --- Background Worker registration ---
    container.register(
        OverdueWorker,
        factory=lambda: OverdueWorker(container.resolve(TaskRepository))
    )

    # --- Background job helper (async now) ---
    async def resolve_background_job():
        """
        Run the OverdueWorker in a background task without blocking FastAPI.
        """
        worker = container.resolve(OverdueWorker)
        import asyncio
        asyncio.create_task(worker.run_periodic())

    container.resolve_background_job = resolve_background_job

    return container


# --- Global container instance ---
_global_container = create_container()


def get_container():
    return _global_container
