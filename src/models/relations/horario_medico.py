from typing import Any, Dict


class HorarioMedico:
    def __init__(self, id_medico: int, id_horario: int):
        self.__id_medico = int(id_medico)
        self.__id_horario = int(id_horario)

    @property
    def id_medico(self) -> int:
        return self.__id_medico

    @id_medico.setter
    def id_medico(self, value: int) -> None:
        self.__id_medico = int(value)

    @property
    def id_horario(self) -> int:
        return self.__id_horario

    @id_horario.setter
    def id_horario(self, value: int) -> None:
        self.__id_horario = int(value)

    def to_dict(self) -> Dict[str, Any]:
        return {"id_medico": self.__id_medico, "id_horario": self.__id_horario}

    @classmethod
    def from_row(cls, row) -> "HorarioMedico":
        return cls(row[0], row[1])

    def __str__(self) -> str:
        return str(self.to_dict())
