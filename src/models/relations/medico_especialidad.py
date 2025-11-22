from typing import Any, Dict


class MedicoEspecialidad:
    def __init__(self, id_medico: int, id_especialidad: int):
        self.__id_medico = int(id_medico)
        self.__id_especialidad = int(id_especialidad)

    @property
    def id_medico(self) -> int:
        return self.__id_medico

    @id_medico.setter
    def id_medico(self, value: int) -> None:
        self.__id_medico = int(value)

    @property
    def id_especialidad(self) -> int:
        return self.__id_especialidad

    @id_especialidad.setter
    def id_especialidad(self, value: int) -> None:
        self.__id_especialidad = int(value)

    def to_dict(self) -> Dict[str, Any]:
        return {"id_medico": self.__id_medico, "id_especialidad": self.__id_especialidad}

    @classmethod
    def from_row(cls, row) -> "MedicoEspecialidad":
        return cls(row[0], row[1])

    def __str__(self) -> str:
        return str(self.to_dict())
