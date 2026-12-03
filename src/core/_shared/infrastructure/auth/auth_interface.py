from abc import ABC, abstractmethod


class AuthServiceInterface(ABC):
    @abstractmethod
    def is_authenticated(self) -> bool:
        raise NotImplementedError()

    @abstractmethod
    def has_role(self, role: str) -> bool:
        raise NotImplementedError()
