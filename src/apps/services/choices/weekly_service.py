from dataclasses import dataclass
from datetime import time


@dataclass(frozen=True, slots=True)
class WeeklyService:
    weekday: int
    start_time: time
    end_time: time
    title: str
    description: str
    location: str

    @property
    def weekday_name(self) -> str:
        weekdays = {
            1: "Lunes",
            2: "Martes",
            3: "Miércoles",
            4: "Jueves",
            5: "Viernes",
            6: "Sábado",
            7: "Domingo",
        }

        return weekdays[self.weekday]


WEEKLY_SERVICES: tuple[WeeklyService, ...] = (
    WeeklyService(
        weekday=2,
        start_time=time(19, 0),
        end_time=time(21, 30),
        title="Culto de Oración",
        description=(
            "Un tiempo de oración, intercesión "
            "y búsqueda de la presencia de Dios."
        ),
        location="Iglesia Central Tarija",
    ),
    WeeklyService(
        weekday=4,
        start_time=time(19, 0),
        end_time=time(21, 30),
        title="Culto de Enseñanza",
        description=(
            "Un tiempo de edificación espiritual "
            "y enseñanza de la Palabra de Dios."
        ),
        location="Iglesia Central Tarija",
    ),
    WeeklyService(
        weekday=7,
        start_time=time(9, 30),
        end_time=time(13, 0),
        title="Culto General",
        description=(
            "Un tiempo de adoración, comunión "
            "y predicación del evangelio."
        ),
        location="Iglesia Central Tarija",
    ),
)