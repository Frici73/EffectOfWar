from .CharacterMain import *

class Barrier(BaseCharacter):
    def __init__(self):
        super().__init__(5250000, 90, 80, 0, 50, 100, 80, 100, 100,
                        "Border\nAd minden társának 75% F-erő pajzsot", 
                        "Hard fall\nMegtámad 1 ellenfelet 150% F-erővel", 
                        "", 
                        "Minden védekezés után nő az Immunrendszere 3%-ot (véglegesen)", 
                        "")

    def AfterAttacked(self, Attacker: BaseCharacter, Dmg: list[DMG]):
        self.ImmuneSystem += 3

    def SkillOne(self):
        ShieldManager(self, self.GetTarget(True), self.PhysicalAttack*0.75, ShieldType.Normal)

    def SkillTwo(self):
        dmg = DMG(self.PhysicalAttack*1.5, self.Punctual, DMGDealt=self.DamageDealt)
        self.Attack([dmg], self.GetTarget(False, count=1))

class Guardian(BaseCharacter):
    def __init__(self):
        super().__init__(4300000, 100, 70, 60, 70, 80, 120, 80, 120,
                        "Selfish slash\nMegtámad minden ellenfelet 100% M-erővel háromszor és a sebzés mértékét megkapja pajzsként", 
                        "Selfless Defense\n25%-os Tanky hatást kap 3 körig", 
                        "", 
                        "Minden képesség használat után ad a többi társának 500% F-erő pajzsot", 
                        "")

    def AfterSkillUse(self, UsedSkill: Skill):
        ShieldManager(self, [self], self.PhysicalAttack*5, ShieldType.Normal)

    def SkillOne(self):
        dmg = DMG(self.PhysicalAttack, self.Punctual, DMGDealt=self.DamageDealt)
        dealt = self.Attack([dmg], self.GetTarget(False))[0]
        ShieldManager(self, [self], dealt, ShieldType.Stealed)

    def SkillTwo(self):
        EffectsGroup(self, "Tanky", (StateEffect.Taunt, 0), (BasicEffect.DMGResistance, 25), Turn=3, identify="Buff").Give(self)

class Bulldozer(BaseCharacter):
    def __init__(self):
        super().__init__(5800000, 120, 20, 0, 20, 100, 100, 100, 100,
                        "Horns\nMegtámad 2 ellenfelet 100% F-erővel", 
                        "Red\n40%-os Tanky hatást kap 1 körig", 
                        "", 
                        "Minden kör elején nő az Immunrendszere 5%-ot véglegesen, nem törölhető", 
                        "")

    def StartOfTurn(self):
        super().StartOfTurn()
        self.ImmuneSystem += 5

    def SkillOne(self):
        dmg = DMG(self.PhysicalAttack, self.Punctual, DMGDealt=self.DamageDealt)
        self.Attack([dmg], self.GetTarget(False, count=2))

    def SkillTwo(self):
        EffectsGroup(self, "Tanky", (StateEffect.Taunt, 0), (BasicEffect.DMGResistance, 40), Turn=1, identify="Buff").Give(self)

class Emerald(BaseCharacter):
    def __init__(self):
        super().__init__(4800000, 30, 40, 100, 30, 125, 130, 100, 100,
                        "Magical Deflect\nAd magának 130% M-erő Counter-t 1 körig + 30% Mágiaismeret", 
                        "Emerald Armor\nAd a csapatának 75% M-erő pajzsot", 
                        "", 
                        "Ha egy csapattag vagy ő maga meghal akkor minden társa kap 300% M-erő pajzsot és minden ellenfél 300% M-erővel sérül", 
                        "")

    def OnTeammateDead(self, teammate: BaseCharacter, attacker: BaseCharacter):
        self.OnSelfDead(attacker)

    def OnSelfDead(self, attacker: BaseCharacter):
        dmg = DMG(MagicalPower=self.MagicalAttack*3, MagicalKnowledge=self.MagicalKnowledge, DMGDealt=self.DamageDealt)
        self.Attack([dmg], self.GetTarget(False, ignoreTaunt=True))

        ShieldManager(self, self.GetTarget(True), self.MagicalAttack*3, ShieldType.Normal)

    def SkillOne(self):
        self.Counter.Set(1, 1.3, MagicalKnowledgeIncrease=30)

    def SkillTwo(self):
        ShieldManager(self, [self], self.MagicalAttack*0.75, ShieldType.Normal)

class Arthur_King(BaseCharacter):
    def __init__(self):
        super().__init__(4800000, 95, 60, 0, 20, 100, 100, 110, 90,
                        "King of Wisdom\nAd magának 1,5% maxélet pajzsot és Taunt-ol 2 körig", 
                        "Excalibur\nMegtámad 1 ellenfelet 5-ször 85% F-erővel és a sebzés 60%-át megkapja pajzsként", 
                        "", 
                        "Minden körben nő a maxhp-ja 3%-ot és a pontossága 1%-ot, végleges és nem törölhető", 
                        "")

    def StartOfTurn(self):
        super().StartOfTurn()
        EffectsGroup(self, "Arthur Passive", (BasicEffect.MaxHP, 5), (BasicEffect.Punctual, 1), removable=False, identify="Buff").Give(self)

    def SkillOne(self):
        ShieldManager(self, [self], self.MaxHitPoints*0.015, ShieldType.Stealed)

    def SkillTwo(self):
        dmg = DMG(self.PhysicalAttack*0.85, self.Punctual, DMGDealt=self.DamageDealt, hit=5)
        dealt = int(self.Attack([dmg], self.GetTarget(False, count=1))[0]*0.6)
        ShieldManager(self, [self], dealt, ShieldType.Normal)

class Fulmare(BaseCharacter):
    def __init__(self):
        super().__init__(4400000, 40, 40, 80, 60, 100, 100, 100, 100,
                        "Sleight of Phantom\nVálaszt 1 ellenfelet, ha van rajta pajzs ellopja a pajzs 50%-át. A kiválasztott ellenfelet 100% M-erővel megtámadja.", 
                        "Phantom Touch\nMegtámad 1 ellenfelet 100% F-erővel és 100% F-védelem ignorálással.", 
                        "", 
                        "Az előző köri pajzsából 30%-ot áthelyezz az új körbe", 
                        "")

    def StartOfTurn(self):
        self.Shield[1] += int(self.Shield[0]*0.3)
        return super().StartOfTurn()

    def SkillOne(self):
        target = self.GetTarget(False, count=1)[0]
        ShieldManager(self, [self], target.StealShield(0.5), ShieldType.Stealed)

        dmg = DMG(MagicalPower=self.MagicalAttack, MagicalKnowledge=self.MagicalKnowledge, DMGDealt=self.DamageDealt)
        self.Attack([dmg], [target])

    def SkillTwo(self):
        dmg = DMG(self.PhysicalAttack, self.Punctual, IgnorePhysicalDefense=100)
        self.Attack([dmg], self.GetTarget(False, count=1))

class Phase(BaseCharacter):
    def __init__(self):
        super().__init__(4200000, 60, 60, 60, 60, 100, 100, 100, 100,
                        "Phase Shield\nAd minden társának 150% F-erő pajzsot / Ad magának 200% F-erő pajzsot", 
                        "Universal Trick\nMegtámad 1 ellenfelet kétszer 200% F-erővel / Növeli minden társának a DMGRes-ét 15%-al 2 körig", 
                        "", 
                        "Minden képesség után Shift-et vált (körkörösen)", 
                        "3-as stackje van, 4 körönként tölt 1-et, játék elején maxon van, a talent hatására Phase-t vált és gyógyul 100% F erővel")

        self.Shift = Shift(2, 0, ShiftMode.Circle)
        self.TalentState = Talent(4, 3, 3)

    def SkillOne(self):
        match self.Shift:
            case 1: ShieldManager(self, self.GetTarget(True), self.PhysicalAttack*1.5, ShieldType.Normal)
            case 2: ShieldManager(self, [self], self.PhysicalAttack*2, ShieldType.Normal)

    def SkillTwo(self):
        match self.Shift:
            case 1: 
                dmg=DMG(self.PhysicalAttack*2, self.Punctual, DMGDealt=self.DamageDealt)
                self.Attack([dmg], self.GetTarget(False, count=1))
            case 2: 
                effect = EffectsGroup(self, "DMG Resistance+", (BasicEffect.DMGResistance, 15), Turn=2, identify="Buff")
                for teammate in self.GetTarget(True):
                    effect.Give(teammate)

    def AfterSkillUse(self, UsedSkill: Skill):
        self.Shift.Shift()

    def Talent(self):
        heal = Heal(HealType.Ability, self.PhysicalAttack, HealMultiple=self.HealMultiple)
        self.Heal(heal, [self])

class Trash(BaseCharacter):
    def __init__(self):
        super().__init__(5300000, 150, 50, 30, 50, 115, 100, 115, 100,
                        "Mouse Horde\nMegtámad 1 ellenfelet 3-szor 75% F-erővel és Taunt hatást tesz rá 1 körig", 
                        "Trash Can\nGyógyul az elveszett életének 2,5%-val és Taunt-ol 1 körig", 
                        "", 
                        "Minden képesség használat után töröl magáról egy DoT hatást", 
                        "Minden debuff lejáratát a csapaton felgyorsítja 1 körrel (DoT-ra nem hat) (4 körös cooldown, 1-es stack)")

        self.TalentState = Talent(4, 0, 1)

    def AfterSkillUse(self, UsedSkill: Skill):
        self.RemoveEffect(self, 1, DoTEffects.ALL)

    def SkillOne(self):
        target = self.GetTarget(False, count=1)
        dmg = DMG(self.PhysicalAttack*0.75, self.Punctual, DMGDealt=self.DamageDealt, hit=3)
        self.Attack([dmg], target)
        EffectsGroup(self, "Taunt", (StateEffect.Taunt, 0), Turn=1, identify="Debuff").Give(target[0])

    def SkillTwo(self):
        EffectsGroup(self, "Taunt", (StateEffect.Taunt, 0), Turn=1, identify="Buff").Give(self)
        heal = Heal(HealType.Ability, int((self.MaxHitPoints-self.HitPoints)*0.025), HealMultiple=self.HealMultiple)
        self.Heal(heal, [self])

    def Talent(self):
        for teammate in self.GetTarget(True):
            for effect in teammate.Effects:
                effect.OverTime(-1, teammate)

class Afterglow(BaseCharacter):
    def __init__(self):
        super().__init__(5300000, 0, 60, 120, 50, 100, 130, 100, 100, 
                        "Light Shield\nAd minden társának 100% M-erő pajzsot",
                        "Glow Gun\nMegtámad 2 ellenfelet 100% M-erővel",
                        "",
                        "kör elején minden társa kap 7% DMG Res növelést 2 körig. + Ha meghal helyett fog foglalni a csatatéren és véd a mögötte álló helyen lévő társának növeli 40%-al a DMG Res-ét és átadja a saját védelmét",
                        "")

    def OnSelfDead(self, attacker: BaseCharacter):
        EffectsGroup(self, "Untouchable", (StateEffect.Untouchable, 0), removable=False, identify="Marker")

    def EndOfTurn(self):
        super().EndOfTurn()

        if self.Dead:
            for teammate in self.Teammates:
                if teammate == self:
                    continue

                if teammate.Slot+1 == self.Slot and teammate.Identity != self:
                    teammate.Identity = self
                    self.DamageResistance = teammate.DamageResistance.copy()
                    self.DamageResistance += 50
                elif teammate.Identity == self:
                    teammate.Identity = teammate

    def StartOfTurn(self):
        if self.Dead:
            return
        super().StartOfTurn()
        effect = EffectsGroup(self, "DMG Resistance+", (BasicEffect.DMGResistance, 7), Turn=2, removable=False, identify="Buff")

    def SkillOne(self):
        ShieldManager(self, self.GetTarget(True), self.MagicalAttack, ShieldType.Normal)

    def SkillTwo(self):
        dmg = DMG(MagicalPower=self.MagicalAttack, MagicalKnowledge=self.MagicalDefense, DMGDealt=self.DamageDealt)
        self.Attack([dmg], self.GetTarget(False, count=2))

class Cooldown(BaseCharacter):
    def __init__(self):
        super().__init__(3500000, 0, 70, 50, 70, 120, 140, 100, 100, 
                        "Deep Sleep\nNöveli a passzív képességének esélyét 15%-al és Tauntol 2 körig (nem törölhető, stackelhető)",
                        "Regenerate\nGyógyítja magát 100% M-erővel és ad magának 100% M-erő pajzsot",
                        "",
                        "Amikor megtámadják 15%-al Sleep-et ad 1 körig a támadónak",
                        "")

        self.chance = 15

    def Unique(self, owner:BaseCharacter, effect:EffectsGroup):
        self.chance -= 15

    def SkillOne(self):
        e = EffectsGroup(self, "Sleepy Taunt", (StateEffect.Taunt, 0), Turn=2, removable=False, identify="Buff")
        e.SetCallbackExpire(self.Unique)
        e.Give(self)
        self.chance += 15

    def SkillTwo(self):
        heal = Heal(HealType.Ability, Magical=self.MagicalAttack, HealMultiple=self.HealMultiple)
        self.Heal(heal, [self])
        ShieldManager(self, [self], self.MagicalAttack, ShieldType.Normal)

    def AfterAttacked(self, Attacker: BaseCharacter, Dmg: list[DMG]):
        EffectsGroup(self, "Sleep", (StateEffect.Sleep, 0), Turn=1, identify="Debuff").Give(Attacker, self.chance)

class Frame(BaseCharacter):
    def __init__(self):
        super().__init__(3300000, 80, 40, 80, 40, 80, 110, 80, 110, 
                        "Bugging\nMegtámad 1 ellenfelet 100% F-erővel kétszer és a sebzés 60%-át megkapja pajzsként",
                        "Blur\nTaunt-ol 2 körig és gyógyul 50% M-erővel",
                        "",
                        "Minden védekezése után kijátssza az utoljára kijátszott képességét",
                        "2 stack 1 kör cooldown és maxon kezd. Minden ellenfél Maxéletét és DMG Res-ét csökkenti 3%-al 3 körig (törölhető)")
        self.last:Skill|None = None
        self.TalentState = Talent(1, 2, 2)

    def SkillOne(self):
        dmg = DMG(self.PhysicalAttack, self.Punctual, DMGDealt=self.DamageDealt, hit=2)
        dealt = int(self.Attack([dmg], self.GetTarget(False, count=1))[0]*0.6)
        ShieldManager(self, [self], dealt, ShieldType.Stealed)
        self.last = Skill.SkillOne

    def SkillTwo(self):
        EffectsGroup(self, "Taunt", (StateEffect.Taunt, 0), Turn=2, identify="Buff").Give(self)
        heal = Heal(HealType.Ability, Magical=self.MagicalAttack*0.5, HealMultiple=self.HealMultiple)
        self.Heal(heal, [self])
        self.last = Skill.SkillTwo

    def Talent(self):
        e = EffectsGroup(self, "Leech", (BasicEffect.Tank, -3), Turn=3, identify="Debuff")
        for enemy in self.GetTarget(False, ignoreTaunt=True):
            e.Give(enemy)
        self.last = Skill.Talent

    def AfterAttacked(self, Attacker: BaseCharacter, Dmg: list[DMG]):
        if self.last != None:
            self.SkillUse(self.last)

class God_of_Dead(BaseCharacter):
    def __init__(self):
        super().__init__(4300000, 60, 60, 0, 60, 75, 100, 75, 100, 
                        "Devil Eyes\n10%-os Tanky hatást kap 2 körig (nem törölhető) és gyógyul 100% M-erővel",
                        "Lord of Hell\nMegtámad 1 ellenfelet és önmagát 110% F-erővel kétszer és nő a DoT immunity-je 30%-al 2 körig",
                        "",
                        "Ha meghal, az ellenfél első karaktere 70%-át elszenvedi az ő sérülésének F-erőként",
                        "")

    def OnSelfDead(self, attacker: BaseCharacter):
        dmg = DMG(int(self.TotalDamageTaken*0.7), AType=AttackType.Reflect)
        self.Attack([dmg], self.GetTarget(False, count=1, ignoreTaunt=True))

    def SkillOne(self):
        heal = Heal(HealType.Ability, Magical=self.MagicalAttack, HealMultiple=self.HealMultiple)
        self.Heal(heal, [self])
        EffectsGroup(self, "Tanky", (StateEffect.Taunt, 0), (BasicEffect.DMGResistance, 10), Turn=2, removable=False, identify="Buff").Give(self)

    def SkillTwo(self):
        dmg = DMG(self.PhysicalAttack, self.Punctual, DMGDealt=self.DamageDealt)
        self.Attack([dmg], self.GetTarget(False, count=1))
        EffectsGroup(self, "DoT Immunity+", (BasicEffect.DoTImmunity, 30), Turn=2, identify="Buff").Give(self)

class Smoke(BaseCharacter):
    def __init__(self):
        super().__init__(3500000, 0, 70, 0, 70, 100, 100, 100, 100, 
                        "Smoke bomb\nEgy ellenfél scared-et kap 1 körig (nem törölhető)",
                        "Wind\nAz összes ellenfél sérül a saját DMGRes-e 100%-val fizikailag",
                        "",
                        "",
                        "Megtámad minden ellenfelet a jelenlegi életük 0,1%-ával és a sebzés 20%-át pajzsként adja a csapatnak (stack 0, max stack 4, cooldown 4)")
        self.TalentState = Talent(4, 0, 4)
        
    def Talent(self):
        dmg = DMG(Punctual=self.Punctual, DMGDealt=self.DamageDealt)
        dealt = 0
        for enemy in self.GetTarget(False, ignoreTaunt=True):
            dmg.PhysicalPower = enemy.MaxHitPoints*0.01
            dealt += self.Attack([dmg], [enemy])[0]
        ShieldManager(self, self.GetTarget(True), int(dealt*0.2), ShieldType.Stealed)

    def SkillOne(self):
        EffectsGroup(self, "Scared", (StateEffect.Scared, 0), Turn=1, removable=False, identify="Debuff").Give(self.GetTarget(False, count=1)[0])

    def SkillTwo(self):
        dmg = DMG(Punctual=self.Punctual, DMGDealt=self.DamageDealt)
        for enemy in self.GetTarget(False):
            dmg.PhysicalPower = enemy.DamageResistance.Value

class Fortune__Teller(BaseCharacter):
    def __init__(self):
        super().__init__(4100000, 0, 50, 80, 40, 100, 130, 100, 130, 
                        "The Future\nKettő körig kap 10%-os Reflect-et és Taunt-ot. (nem törölhető)",
                        "Sleepy\nMegtámad 1 random ellenfelet (taunt-ot figyelve) 100% M-erővel. Ha Taunt-os ellenfelet támad meg Sleep-et ad neki 1 körig",
                        "",
                        "Védekezés után növeli a csapatának sebzését 7%-al 3 körig",
                        "")

    def AfterAttacked(self, Attacker: BaseCharacter, Dmg: list[DMG]):
        e = EffectsGroup(self, "Damage Dealt+", (BasicEffect.DMGDealt, 7), Turn=3, identify="Buff")
        for teammate in self.GetTarget(True):
            e.Give(teammate)

    def SkillOne(self):
        self.Reflect.Set(10, 2)
        EffectsGroup(self, "Taunt", (StateEffect.Taunt, 0), identify="Buff", Turn=2).Give(self)

    def SkillTwo(self):
        target = self.GetTarget(False, TargetLogic.Random, 1)[0]
        dmg = DMG(MagicalPower=self.MagicalAttack, MagicalKnowledge=self.MagicalKnowledge, DMGDealt=self.DamageDealt)
        self.Attack([dmg], [target])
        if target.Taunt:
            EffectsGroup(self, "Sleep", (StateEffect.Sleep, 0), Turn=1, identify="Debuff").Give(target)

class Szun__Vu_Kung(BaseCharacter):
    def __init__(self):
        super().__init__(3800000, 110, 40, 30, 30, 75, 75, 85, 120, 
                        "Clone Horde\nTauntol 2 körig és 100% F erővel támad meg egy random ellenfelet (ha van klón akkor az tauntol)",
                        "",
                        "",
                        "Ha sebeznek a klónjai akkor ő sérül a sebzés 50%-val",
                        "Leidéz max 2 klónt (stack függő) mindegyik után sérül 3% maxhp-t. cooldown 2, stack 2, kezdő stack 1. (a klónok  az életének 30%-ával rendelkeznek")

    @property
    def __HaveClone(self):
        clones = []
        for teammate in self.Teammates:
            if isinstance(teammate, Szun__Vu_Kung) and teammate != self:
                clones.append(teammate)
        return clones

    def SkillOne(self):
        dmg = DMG(self.PhysicalAttack, self.Punctual, DMGDealt=self.DamageDealt)
        self.Attack([dmg], self.GetTarget(False, TargetLogic.Random, 1))
        if len(self.__HaveClone) == 0:
            return
        EffectsGroup(self, "Taunt", (StateEffect.Taunt, 0), Turn=2, identify="Buff").Give(self)

    def Talent(self):
        class Szun__Vu_Kung_Clone(Szun__Vu_Kung):
            def __init__(self, master:Szun__Vu_Kung):
                hp:int = master.HitPoints*0.3
                self.MaxHitPoints.Reset(hp)
                self.HitPoints.Reset(hp)

            @property
            def __HaveClone(self): # Így a klón mindig kap Taunt-ot a k1 miatt (ez egyszerűbb, mint a k1-et újra írni kiszedve az if-et belőle)
                return []

            @classmethod
            def cloning(cls, master:Szun__Vu_Kung, count:int) -> list[BaseCharacter]:
                clones:list[BaseCharacter] = []
                for i in range(count):
                    clones.append(cls(master))
                return clones

        count = self.TalentState.Stack+1
        dmg = DMG(PhysicalPower=self.MaxHitPoints*0.03*count, AType=AttackType.Reflect)
        self.Attack([dmg], [self])
        self.Teammates.extend(Szun__Vu_Kung_Clone.cloning(self, count))

class Horse(BaseCharacter):
    def __init__(self):
        super().__init__(4700000, 70, 55, 0, 35, 90, 50, 90, 90, 
                        "Sprint\nAd magának és egy társának 100% F-erő pajzsot",
                        "Kick\nMegtámad 1 ellenfelet 100% F-erővel és 20%-os glass-t ad neki 1 körig",
                        "",
                        "Ha megtámadják akkor kijátsza a második képességét, de nem ad glass debuffot",
                        "")

    def SkillOne(self):
        targets = self.GetTarget(True, count=1)
        targets.append(self)
        ShieldManager(self, targets, self.PhysicalAttack, ShieldType.Normal)

    def SkillTwo(self, glassOn:bool=True):
        target = self.GetTarget(False, count=1)
        dmg = DMG(self.PhysicalAttack, self.Punctual, DMGDealt=self.DamageDealt)
        self.Attack([dmg], target)

        if not glassOn:
            return

        EffectsGroup(self, "Glass", (StateEffect.Taunt, 0), (BasicEffect.DMGResistance, -20), Turn=1, identify="Debuff").Give(target[0])

    def AfterAttacked(self, Attacker: BaseCharacter, Dmg: list[DMG]):
        self.SkillTwo(False)

class Fix(BaseCharacter):
    def __init__(self):
        super().__init__(2750000, 30, 30, 80, 30, 75, 130, 90, 100, 
                        "Repair On\nA %-osan legnagyobb életű ellenfélre 15%-os Life Pact-et rak 1 körig (nem törölhető)",
                        "Self Destruct\nTaunt és 7%-os Fall hatást kap 2 körig",
                        "",
                        "50%-os DoT Immunity-val kezdi a játékot",
                        "")

        EffectsGroup(self, "DoT Immunity+", (BasicEffect.DoTImmunity, 50), identify="Buff").Give(self)

    def SkillOne(self):
        target = self.GetTarget(False, TargetLogic.BiggestHpPercent, 1, True)[0]
        EffectsGroup(self, "Life Pact", (ComplexEffects.LifePact, 15), Turn=1, removable=False, identify="Debuff").Give(target)

    def SkillTwo(self):
        EffectsGroup(self, "Taunt & Fall", (StateEffect.Taunt, 0), (DoTEffects.Fall, 7), Turn=2, identify="Buff").Give(self)

class Paladin(BaseCharacter):
    def __init__(self):
        super().__init__(4000000, 60, 40, 60, 40, 100, 100, 100, 100, 
                        "Holy Power\nGyógyítsd minden társad 100% M&F erővel",
                        "Break of Oath\nMegtámad 1 ellenfelet 300% M&F-erővel. Sleep-et kap 1 körig",
                        "",
                        "Minden körben amikor játszik ki képességet a legkisebb életű társa kap 100% M erő pajzsot",
                        "")
        self.Turn:bool = False

    def EndOfTurn(self):
        super().EndOfTurn()
        if not self.Turn:
            return
        ShieldManager(self, self.GetTarget(True, TargetLogic.LowestHp, 1), self.MagicalAttack, ShieldType.Normal)
        self.Turn = False

    def SkillOne(self):
        heal = Heal(HealType.Ability, self.PhysicalAttack, self.MagicalAttack, self.HealMultiple)
        self.Heal(heal, self.GetTarget(True))
        self.Turn = True

    def SkillTwo(self):
        dmg = DMG(self.PhysicalAttack*3, self.Punctual, self.MagicalAttack*3, self.MagicalKnowledge, self.DamageDealt)
        self.Attack([dmg], self.GetTarget(False, count=1))
        self.Turn = True
