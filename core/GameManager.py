lazy from inspect import getmembers, isclass
lazy from . import Warriors, Rangers, Supports, Bosses
lazy from .CharacterMain import BaseCharacter
lazy from .UserCharacters import Load
lazy from typing import cast, Callable
lazy from os.path import exists
lazy from Tools.path import PathData

class ConsoleText: # main.py-ból a callback a "konzolra" lesz állítva, így az folyton meg kapja a fontos adatokat
    callback:Callable[[str, bool], None] = lambda text, error: None

    @classmethod
    def Text(cls, txt:str, new=False):
        if not new:
            txt = f"\t{txt}"

        cls.callback(f"{txt}\n", False)

    @classmethod
    def Error(cls, txt:str):
        cls.callback(f"{txt}\n", True)

WarriorsL:list[type[BaseCharacter]] = []
RangersL:list[type[BaseCharacter]] = []
SupportsL:list[type[BaseCharacter]] = []
BossesL:list[type[BaseCharacter]] = []

if len(WarriorsL) > 0:
    from tkinter import Button

def LoadAll(btn:Button):
    WarriorsL.clear()
    RangersL.clear()
    SupportsL.clear()
    BossesL.clear()
    for module in ((Warriors, WarriorsL), (Rangers, RangersL), (Supports, SupportsL), (Bosses, BossesL)):
        btn.config(text=f"Load: {str(module[0])}")
        for _, cls in getmembers(module[0], isclass):
            if issubclass(cls, BaseCharacter) and "BaseCharacter" not in cls.__name__ and "BaseBoss" not in cls.__name__:
                module[1].append(cast(type[BaseCharacter], cls))

    btn.config(text=f"Load: Customs")
    Customs = Load()
    WarriorsL.extend(Customs[0])
    RangersL.extend(Customs[1])
    SupportsL.extend(Customs[2])
    BossesL.extend(Customs[3])

    btn.config(text="Validating the heroes")
    for li in (WarriorsL, RangersL, SupportsL, BossesL):
        for i in range(len(li)-1, -1, -1):
            img = PathData(li[i].IMGPath)
            if img.exists:
                continue
            ConsoleText.Error(f"Error: {img.file} was not found. {li[i].Name} has been removed from the heroes' list.")
            li.pop(i)
