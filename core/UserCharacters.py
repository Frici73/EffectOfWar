from . import BASEPATH
from .CharacterMain import * # Amit a CharacterMain importál azt átveszi ezzel
lazy from inspect import isclass
lazy from typing import cast
lazy from os.path import join

CustomWarriors:list[type[BaseCharacter]] = []
CustomRangers:list[type[BaseCharacter]] = []
CustomSupports:list[type[BaseCharacter]] = []
CustomBosses:list[type[BaseCharacter]] = []

def Load():
    CustomWarriors.clear()
    CustomRangers.clear()
    CustomSupports.clear()
    CustomBosses.clear()
    namespace = globals().copy()

    with open(join(BASEPATH, "Resources", "Custom.txt")) as f:
        exec(f.read(), namespace)

    for name, cls in namespace.items():
        if not isclass(cls):
            continue

        if cls.__module__ != "__main__" and name not in namespace:
            continue

        if cls is BaseCharacter or cls is BaseBoss:
            continue

        if issubclass(cls, BaseBoss):
            CustomBosses.append(cast(type[BaseCharacter], cls))
        elif issubclass(cls, BaseCharacter):
            match cls.HeroType:
                case "warrior":
                    CustomWarriors.append(cast(type[BaseCharacter], cls))
                case "ranger":
                    CustomRangers.append(cast(type[BaseCharacter], cls))
                case "support":
                    CustomSupports.append(cast(type[BaseCharacter], cls))

    return CustomWarriors, CustomRangers, CustomSupports, CustomBosses
