from abc import ABC, abstractmethod

# kolko riadkov sa najviac nacita do tabulky
ROW_LIMIT = 100


class Module(ABC):
    def __init__(self, root):
        self.root = root
        self.values = []
        self.selected = False
        self.des = []
        # celkovy pocet zaznamov pri poslednom load(), None = nacitane vsetky
        self.total = None

    @abstractmethod
    def add(self):
        pass
    @abstractmethod
    def edit(self,tree):
        pass
    @abstractmethod
    def delete(self):
        pass
    @abstractmethod
    def load(self):
        return self.values