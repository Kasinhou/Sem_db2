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
        # True = nacitat vsetky riadky, nie len ROW_LIMIT (tlacidlo pod tabulkou)
        self.show_all = False

    # limit pre list_* funkcie, volat az po nastaveni self.total
    def row_limit(self):
        return self.total if self.show_all else ROW_LIMIT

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