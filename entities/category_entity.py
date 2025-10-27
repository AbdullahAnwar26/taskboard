from dataclasses import dataclass

@dataclass
class CategoryEntity:
    id: str | None
    name: str
    description: str | None = None
