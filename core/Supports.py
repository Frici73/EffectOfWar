from .CharacterMain import *

class Joker(BaseCharacter):
    def __init__(self):
        super().__init__(2800000, 30, 30, 130, 80, 130, 110, 90, 100, 
                        "Gum Hammer\nMegtámad 1 ellenfelet 100% M-erővel és a sebzés 70%-val gyógyítja a csapatát",
                        "Sensitive Humor\nMinden társának növeli az M-védelmét 20%-kal 3 körig",
                        "",
                        "Minden képesség használat után gyógyul 60% M-erővel",
                        "")

    def SkillOne(self):
        dmg = DMG(MagicalPower=self.MagicalAttack, MagicalKnowledge=self.MagicalKnowledge, DMGDealt=self.DamageDealt)
        dealt = self.Attack([dmg], self.GetTarget(False, count=1))[0]

        heal = Heal(HealType.Lifesteal, int(dealt*0.7))
        self.Heal(heal, self.GetTarget(True))

    def SkillTwo(self):
        e = EffectsGroup(self, "Magical Defense+", (BasicEffect.MagicalDefense, 20), Turn=3, identify="Buff")
        for teammate in self.GetTarget(True):
            e.Give(teammate)

    def AfterSkillUse(self, UsedSkill: Skill):
        heal = Heal(HealType.Ability, Magical=self.MagicalAttack*0.6, HealMultiple=self.HealMultiple)
        self.Heal(heal, [self])

class Doctor(BaseCharacter):
    def __init__(self):
        super().__init__(3200000, 150, 50, 0, 10, 70, 100, 120, 105, 
                        "Two Pill\nMinden társát gyógyítja 100% F erővel",
                        "Vaccination\nMegtámad 1 80% F-erővel ellenfelet és 20% Infect-et ad neki 2 körig",
                        "",
                        "Kör végén a legalacsonyabb életű társának ad Border hatást 1 körig",
                        "")

    def EndOfTurn(self):
        super().EndOfTurn()
        EffectsGroup(self, "Border", (StateEffect.Border, 0), Turn=1, identify="Buff").Give(self.GetTarget(True, TargetLogic.LowestHp, 1)[0])

    def SkillOne(self):
        heal = Heal(HealType.Ability, self.PhysicalAttack, HealMultiple=self.HealMultiple)
        self.Heal(heal, self.GetTarget(True))

    def SkillTwo(self):
        target = self.GetTarget(False, count=1)
        dmg = DMG(self.PhysicalAttack*0.8, self.Punctual, DMGDealt=self.DamageDealt)
        self.Attack([dmg], target)
        EffectsGroup(self, "Infect", (BasicEffect.Infect, -20), Turn=2, identify="Debuff").Give(target[0])

class Virus(BaseCharacter):
    def __init__(self):
        super().__init__(3800000, 100, 20, 70, 40, 90, 110, 90, 110, 
                        "Avoid\nMinden társát gyógyítja 100% M-erővel",
                        "Infection\nMinden ellenfél kap 15%-os Infect hatást 1 körig (törölhető)",
                        "",
                        "Minden ütés után amit kap csökkenti a támadója Immunrendszerét 1%-kal (törölhető)",
                        "")

    def SkillOne(self):
        heal = Heal(HealType.Ability, Magical=self.MagicalAttack, HealMultiple=self.HealMultiple)
        self.Heal(heal, self.GetTarget(True))

    def SkillTwo(self):
        effect = EffectsGroup(self, "Infect", (BasicEffect.Infect, -15), Turn=1, identify="Debuff")
        for enemy in self.GetTarget(False, ignoreTaunt=True):
            effect.Give(enemy)

    def AfterAttacked(self, Attacker: BaseCharacter, Dmg: list[DMG]):
        EffectsGroup(self, "ImmuneSystem-", (BasicEffect.ImmuneSystem, -1), identify="Debuff").Give(Attacker)

class Alchemist(BaseCharacter):
    def __init__(self):
        super().__init__(3400000, 70, 40, 70, 30, 85, 110, 85, 110, 
                        "Lifecircle\nGyógyít minden csapattagot 140% M-erővel",
                        "1 year\nGyógyít 1 társat 280% F-erővel",
                        "",
                        "700000-ig tölti a Charge-át a healel amit kioszt. Ha a charge feltölt töröl minden társról minden debuffot és csökkenti minden ellenfél DMGRes-ét 10%-kal 4 körig",
                        "")

        self.Charge = CheckedStatBlock(700000)
        self.Charge.OnChange(self.Unique)

    def Unique(self, o:int, n:int, c:StatBlock):
        if n != self.Charge.Init:
            return

        self.Charge.Reset()

        for teammate in self.GetTarget(True):
            teammate.RemoveEffect(self, Effect="debuff")

        e = EffectsGroup(self, "Damage Resistance-", (BasicEffect.DMGResistance, -10), Turn=4, identify="Debuff")
        for enemy in self.GetTarget(False, ignoreTaunt=True):
            e.Give(enemy)

    def SkillOne(self):
        heal = Heal(HealType.Ability, Magical=self.MagicalAttack*1.4, HealMultiple=self.HealMultiple)
        self.Charge += self.Heal(heal, self.GetTarget(True))[0]

    def SkillTwo(self):
        heal = Heal(HealType.Ability, Magical=self.MagicalAttack*2.8, HealMultiple=self.HealMultiple)
        self.Charge += self.Heal(heal, self.GetTarget(True, count=1))[0]

class Merlin(BaseCharacter):
    def __init__(self):
        super().__init__(2600000, 0, 20, 100, 30, 120, 120, 100, 100, 
                        "Preparation\nGyógyítja a csapatot az ellenfél maxélet átlagának 0.3%-ával",
                        "Focus spell\nA legkisebb életű ellenfélre Taunt-ot tesz 1 körig",
                        "",
                        "Kör végén a legkisebb életű társa kap 15-os reincarnation hatás 1 körig, a másik két társát pedig gyógyítja 20% M erővel",
                        "")

    def EndOfTurn(self):
        super().EndOfTurn()

        teammates= self.GetTarget(True, TargetLogic.LowestHp)
        EffectsGroup(self, "Reincarnation", (ComplexEffects.Reincarnation, 15), Turn=1, identify="Buff").Give(teammates[0])

        heal = Heal(HealType.Ability, Magical=self.MagicalAttack*0.2, HealMultiple=self.HealMultiple)
        self.Heal(heal, teammates[1:])

    def SkillOne(self):
        enemies = self.GetTarget(False, ignoreTaunt=True)
        avg = int(sum(enemy.MaxHitPoints for enemy in enemies)//len(enemies)*0.03)
        heal = Heal(HealType.Ability, Magical=avg, HealMultiple=self.HealMultiple)
        self.Heal(heal, self.GetTarget(True))

    def SkillTwo(self):
        EffectsGroup(self, "Taunt", (StateEffect.Taunt, None), Turn=1, identify="Debuff").Give(self.GetTarget(False, TargetLogic.LowestHp, 1, True)[0])

class Garden(BaseCharacter):
    def __init__(self):
        super().__init__(4000000, 30, 40, 80, 40, 125, 140, 100, 100, 
                        "Autumn\nMegtámad 1 ellenfelet 2-szer 90% M-erővel",
                        "Spring\nGyógyít minden társat 60% M erővel",
                        "",
                        "Minden képesség használat előtt ad az egész csapatnak 1-1 leaf jelölőt +minden aktív leaf jelölő után ami  a csapaton van nő az M ereje 7%-ot. Leaf: 3  körig tart, törlődéskor 17%-os Mana charger HoT-ot 3 körig. Maximum 3 leaf lehet egy társon.",
                        "")

    def RemoveLeaf(self, owner:BaseCharacter, remover:BaseCharacter, effect:EffectsGroup):
        EffectsGroup(self, "Mana Charge", (HoTEffects.ManaCharge, 17), Turn=3, identify="HoT").Give(owner)

    def MagicalInc(self, o:BaseCharacter, effect:EffectsGroup):
        self.MagicalAttack -= int(self.MagicalAttack.Init*0.07)

    def BeforeSkillUse(self, UsedSkill: Skill):
        leaf = EffectsGroup(self, "Leaf", Turn=3, identify="Marker", removable=False)
        leaf.SetCallbackRemove(self.RemoveLeaf)
        leaf.SetCallbackExpire(self.MagicalInc)

        for teammates in self.GetTarget(True):
            if Count(teammates.Effects, "Leaf") > 2:
                continue
            
            leaf.Give(teammates)
            self.MagicalAttack += int(self.MagicalAttack.Init*0.07)

    def SkillOne(self):
        dmg = DMG(MagicalPower=self.MagicalAttack*0.9, MagicalKnowledge=self.MagicalKnowledge, DMGDealt=self.DamageDealt, hit=2)
        self.Attack([dmg], self.GetTarget(False, count=1))

    def SkillTwo(self):
        heal = Heal(HealType.Ability, Magical=self.MagicalAttack*0.6, HealMultiple=self.HealMultiple)
        self.Heal(heal, self.GetTarget(True))

class Feather(BaseCharacter):
    def __init__(self):
        super().__init__(2700000, 80, 0, 50, 0, 150, 130, 150, 130, 
                        "Feather Fall\nGyógyítja 2 társát 150% M-erővel",
                        "Breeze\nMegtámadja az összes ellenfelet 100% F-erővel és 5%-os Fear-t tesz rájuk 1 körig",
                        "",
                        "Minden kör elején növeli a regenerációját 7% elvesztett élettel",
                        "")

    def EndOfTurn(self):
        super().EndOfTurn()
        heal = Heal(HealType.Regeneration, int((self.MaxHitPoints-self.HitPoints)//0.07))
        self.Heal(heal, [self])

    def SkillOne(self):
        heal = Heal(HealType.Ability, Magical=self.MagicalAttack*1.5, HealMultiple=self.HealMultiple)
        self.Heal(heal, self.GetTarget(True, count=2))

    def SkillTwo(self):
        enemies = self.GetTarget(False)
        dmg = DMG(self.PhysicalAttack, self.Punctual, DMGDealt=self.DamageDealt)
        effect = EffectsGroup(self, "Name", (ComplexEffects.Fear, 5), Turn=1, identify="Debuff")
        self.Attack([dmg], enemies)
        for enemy in enemies:
            effect.Give(enemy)

class Connection(BaseCharacter):
    def __init__(self):
        super().__init__(3400000, 50, 50, 100, 40, 110, 125, 100, 110, 
                        "Transfer\nMegtámad 1 ellenfelet 150% M erővel és a sebzés 1.5%-ával gyógyítja a %-osan legkisebb életű társát",
                        "Distribution\nA %-osan legmagasabb életű társát sebzi a csapat többi tagjának az 5% elvesztett életével és őket pedig gyógyítja annyival",
                        "",
                        "Minden képesség használat után gyógyítja a társait 100% F-erővel",
                        "")

    def AfterSkillUse(self, UsedSkill: Skill):
        heal = Heal(HealType.Ability, self.PhysicalAttack, HealMultiple=self.HealMultiple)
        self.Heal(heal, self.GetTarget(True))

    def SkillOne(self):
        dmg = DMG(MagicalPower=self.MagicalAttack*1.5, MagicalKnowledge=self.MagicalKnowledge, DMGDealt=self.DamageDealt)
        dealt = int(self.Attack([dmg], self.GetTarget(False, count=1))[0]*1.5)
        heal = Heal(HealType.Ability, Physical=dealt, HealMultiple=self.HealMultiple)
        self.Heal(heal, self.GetTarget(True, TargetLogic.LowestHpPercent, 1))

    def SkillTwo(self):
        mates = self.GetTarget(True, TargetLogic.BiggestHpPercent)
        dmg = DMG(AType=AttackType.Reflect)
        for HealedAlly in mates[1:]:
            losted = int((HealedAlly.MaxHitPoints-HealedAlly.HitPoints)*0.05)
            dmg.PhysicalPower += losted
            heal = Heal(HealType.Ability, Magical=losted//100, HealMultiple=self.HealMultiple)
            self.Heal(heal, [HealedAlly])

        self.Attack([dmg], mates[:1])

class Eternal(BaseCharacter):
    def __init__(self):
        super().__init__(3700000, 70, 40, 70, 40, 120, 100, 120, 100, 
                        "Switched Heal\nMinden társát gyógyítja 100% M vagy F erővel (amelyik nagyobb)",
                        "Eternal Power\nMegtámad 1 ellenfelet kétszer, egyszer 100% F-erővel, majd 100% M-erővel",
                        "",
                        "Ha sérül akkor a sérülés 0.5%-val gyógyítja a többi társát mágikusan",
                        "Minden társának ad 40%-os HP drop hatást 1 körig (cooldown 5 kör, stack 1, játék elején 0 a stack)")

        self.TalentState = Talent(5, 0, 1)

    def AfterAttacked(self, Attacker: BaseCharacter, Dmg: list[DMG]):
        heal = Heal(HealType.Ability, Magical=int(sum(self.DMGFromLastHits)*0.005), HealMultiple=self.HealMultiple)
        mates = self.GetTarget(True)
        mates.remove(self)

        self.Heal(heal, mates)

    def SkillOne(self):
        heal = Heal(HealType.Ability, HealMultiple=self.HealMultiple)
        if self.MagicalAttack > self.PhysicalAttack:
            heal.Magical = self.MagicalAttack.Value
        else:
            heal.Physical = self.PhysicalAttack.Value

        self.Heal(heal, self.GetTarget(True))

    def SkillTwo(self):
        dmg1 = DMG(self.PhysicalAttack, self.Punctual, DMGDealt=self.DamageDealt)
        dmg2 = DMG(MagicalPower=self.MagicalAttack, MagicalKnowledge=self.MagicalKnowledge, DMGDealt=self.DamageDealt)
        self.Attack([dmg1, dmg2], self.GetTarget(False, count=1))

class Snake(BaseCharacter):
    def __init__(self):
        super().__init__(3800000, 120, 40, 0, 20, 100, 100, 120, 100, 
                        "Antidote\nGyógyít egy társat 100% F-erővel",
                        "Poison\nMegtámad 1 ellenfelet 80% F-erővel és 75%-os Poison-t ad neki 2 körig",
                        "",
                        "Ha játszott ki képességet akkor a kör végén kap 1 Speed jelölőt. Védekezéskor Speed jelölő Snaken * 3% eséllyel visszagyógyulja a támadás 75%-át (halálból nem hozza vissza). A speed jelölő 7 körig tart",
                        "")

        self.SkillUsed = False

    def AfterAttacked(self, Attacker: BaseCharacter, Dmg: list[DMG]):
        count = Count(self.Effects, "Speed") 
        if count == 0 or randint(0, 100) > count*3:
            return
        
        damaged = sum(self.DMGFromLastHits)
        heal = Heal(HealType.Lifesteal, int(damaged*0.75))
        self.Heal(heal, [self])

    def EndOfTurn(self):
        super().EndOfTurn()
        if not self.SkillUsed:
            return

        self.SkillUsed = False
        EffectsGroup(self, "Speed", Turn=7, removable=False, identify="Marker").Give(self)

    def SkillOne(self):
        heal = Heal(HealType.Ability, self.PhysicalAttack, HealMultiple=self.HealMultiple)
        self.Heal(heal, self.GetTarget(True, count=1))

    def SkillTwo(self):
        target = self.GetTarget(False, count=1)
        dmg = DMG(self.PhysicalAttack*0.8, self.Punctual, DMGDealt=self.DamageDealt)
        self.Attack([dmg], target)

        EffectsGroup(self, "Poison", (DoTEffects.Poison, 75), Turn=2, identify="DoT").Give(target[0])

class Grandmother(BaseCharacter):
    def __init__(self):
        super().__init__(2750000, 30, 30, 110, 50, 90, 125, 85, 95, 
                        "Feeding\nMinden társának ad 1-1 különböző süti jelölőt 2 körig",
                        "Food poisoning\nMinden ellenfélnek kioszt 100%-os Poison-t 2 körig",
                        "",
                        "1) Vanília: m és f erő +20% 2) Csoki: manaérzékenység és immunrendszer +20% 3) eper: m és f védelem +20% 4) banán: debuffimmunity és maxhp +15%. Amikor a sütik lejárnak a hordozóikat gyógyítja 100% M-erővel. (3 körig tartanak)",
                        "")

    def Unique(self, owner:BaseCharacter, effect:EffectsGroup):
        heal = Heal(HealType.Ability, Magical=self.MagicalAttack, HealMultiple=self.HealMultiple)
        self.Heal(heal, [owner])

    def SkillOne(self):
        cookies: list[EffectsGroup] = [
            EffectsGroup(self, "Vanília", (BasicEffect(34), 20), Turn=3, removable=False, identify="Marker"),
            EffectsGroup(self, "Csoki", (BasicEffect(272), 20), Turn=3, removable=False, identify="Marker"),
            EffectsGroup(self, "Eper", (BasicEffect(68), 20), Turn=3, removable=False, identify="Marker"),
            EffectsGroup(self, "Banán", (BasicEffect(4057), 15), Turn=3, removable=False, identify="Marker")
        ]

        for teammate in self.GetTarget(True):
            cookie = choice(cookies)
            cookies.remove(cookie)
            cookie.SetCallbackExpire(self.Unique)
            cookie.Give(teammate)

    def SkillTwo(self):
        effect = EffectsGroup(self, "Poison", (DoTEffects.Poison, 100), Turn=2, identify="DoT")
        for enemy in self.GetTarget(False, ignoreTaunt=True):
            effect.Give(enemy)

class Equality(BaseCharacter):
    def __init__(self):
        super().__init__(4200000, 80, 30, 30, 30, 100, 70, 100, 105, 
                        "Equal hitpoint\nMegtámad 1 ellenfelet 100% F erővel és ignorálja a védelmének 40%-át, a sebzés 70%-ával gyógyítja a teljes csapatot (fizikailag)",
                        "Equal shield\nMegtámad 1 ellenfelet 100% F erővel és ignorálja a védelmének 40%-át, a sebzés 70%-át pajszként adja a csapatnak",
                        "",
                        "Minden 3. képessége ad a társainak 25% Debuff immunity-t 3 körig",
                        "Minden csapattársat és ellenfelet maxéletre gyógyít  (stack 1, cooldown: végtelen)")

        self.TalentState = Talent(-1, 1, 1)
        self.Counting = StatBlock(3, self.Unique)

    def Unique(self, old:int, new:int, statBlock:StatBlock):
        if new != 3:
            return

        self.Counting.Reset()
        effect = EffectsGroup(self, "Debuff Immunity+", (BasicEffect.DebuffImmunity, 25), Turn=3, identify="Buff")
        for teammate in self.GetTarget(True):
            effect.Give(teammate)

    def AfterSkillUse(self, UsedSkill: Skill):
        self.Counting += 1

    def Talent(self):
        heal = Heal(HealType.Ability, HealMultiple=1)
        for hero in self.Teammates+self.Enemies:
            heal.Physical = hero.MaxHitPoints-hero.HitPoints
            self.Heal(heal, [hero])

    def SkillOne(self):
        dmg = DMG(self.PhysicalAttack, self.Punctual, DMGDealt=self.DamageDealt, IgnorePhysicalDefense=40)
        dealt = int(self.Attack([dmg], self.GetTarget(False, count=1))[0]*0.7)
        heal = Heal(HealType.Lifesteal, dealt, HealMultiple=self.HealMultiple)
        self.Heal(heal, self.GetTarget(True))

    def SkillTwo(self):
        dmg = DMG(self.PhysicalAttack, self.Punctual, DMGDealt=self.DamageDealt, IgnorePhysicalDefense=40)
        dealt = int(self.Attack([dmg], self.GetTarget(False, count=1))[0]*0.7)
        ShieldManager(self, self.GetTarget(True), dealt, ShieldType.Stealed)

class Collect(BaseCharacter):
    def __init__(self):
        super().__init__(2800000, 30, 20, 100, 50, 130, 100, 100, 100, 
                        "Help on weak\nGyógyítja 1 társat (tauntot figyelve) 75*csapat létszám% M erővel",
                        "Mirror\nMinden társának ad 20%-os Reflect-et, 2 körig",
                        "",
                        "Mikor egy ellenfél kap buffot gyógyul 20% M erővel",
                        "")

    def AfterEnemyGetEffect(self, giver: BaseCharacter, Enemy: BaseCharacter, effect: EffectsGroup):
        if effect.Identify != "Buff":
            return

        heal = Heal(HealType.Ability, Magical=self.MagicalAttack*0.2, HealMultiple=self.HealMultiple)
        self.Heal(heal, [self])

    def SkillOne(self):
        heal = Heal(HealType.Ability, Magical=self.MagicalAttack*0.75*len(self.Teammates))
        self.Heal(heal, self.GetTarget(True, ignoreTaunt=False))

    def SkillTwo(self):
        for teammate in self.GetTarget(True):
            teammate.Reflect.Set(20, 2)

class Further(BaseCharacter):
    def __init__(self):
        super().__init__(2400000, 0, 30, 90, 20, 100, 120, 100, 130, 
                        "Just a cut\nGyógyítja minden társát 110% M-erővel",
                        "Hype\nA legnagyobb életű társának ad 30%-os Tanky hatást 2 körig",
                        "",
                        "Mikor sérül 1 társa akkor minden társának megnöveli a manaérzékenységét 3%-al 5 körig",
                        "")

    def AfterTeammateAttacked(self, Attacker: BaseCharacter, Dmg: list[DMG], Teammate: BaseCharacter, taked:int):
        effect = EffectsGroup(self, "Mana Sensitive+", (BasicEffect.ManaSensitive, 3), Turn=5, identify="Buff")
        for teammate in self.GetTarget(True):
            effect.Give(teammate)

    def SkillOne(self):
        heal = Heal(HealType.Ability, Magical=self.MagicalAttack*1.1, HealMultiple=self.HealMultiple)
        self.Heal(heal, self.GetTarget(True))

    def SkillTwo(self):
        EffectsGroup(self, "Tanky", (BasicEffect.DMGResistance, 30), (StateEffect.Taunt, 0), Turn=2, identify="Buff").Give(self.GetTarget(True, TargetLogic.BiggestHp, count=1)[0])

class Reverse(BaseCharacter):
    def __init__(self):
        super().__init__(2700000, 0, 30, 90, 40, 130, 100, 130, 100, 
                        "Reversed State\nGyógyít 1 ellenfelet 100% M-erővel és ad neki 50%-os Glass-t 1 körig",
                        "Before Life\nGyógyítja 2 társát 90% M-erővel",
                        "",
                        "4 körönként életet cserél a legnagyobb életű ellenféllel",
                        "")

        self.counting:int = 0 

    def SkillOne(self):
        target = self.GetTarget(False, count=1)
        self.Heal(Heal(HealType.Ability, Magical=self.MagicalAttack, HealMultiple=self.HealMultiple), target)
        EffectsGroup(self, "Glass", (StateEffect.Taunt, 0), (BasicEffect.DMGResistance, -50), Turn=1, identify="Debuff").Give(target[0])

    def SkillTwo(self):
        heal = Heal(HealType.Ability, Magical=self.MagicalAttack*0.9, HealMultiple=self.HealMultiple)
        self.Heal(heal, self.GetTarget(True, count=2))

    def EndOfTurn(self):
        super().EndOfTurn()
        self.counting += 1
        if self.counting != 4:
            return

        self.counting = 0
        enemy = self.GetTarget(False, TargetLogic.BiggestHp, 1, True)[0]
        newHP = enemy.HitPoints.Value
        oldHP = self.HitPoints.Value

        # self hp
        self.HitPoints -= self.HitPoints
        self.HitPoints += newHP

        correctValue = self.MaxHitPoints - self.HitPoints # ez negatív érték, ha több élete van, mint kéne
        if correctValue < 0:
            self.HitPoints += correctValue # + - -> - 

        self.TotalHealing += max(0, newHP+correctValue-oldHP)

        # enemy hp
        enemy.HitPoints -= enemy.HitPoints
        enemy.HitPoints += oldHP

        correctValue = enemy.MaxHitPoints - enemy.HitPoints
        if correctValue < 0:
            enemy.HitPoints += correctValue

        self.TotalDamageDealt += max(0, oldHP-newHP+correctValue)

class Cowgirl(BaseCharacter):
    def __init__(self):
        super().__init__(3300000, 90, 35, 0, 30, 100, 100, 100, 110, 
                        "Fatty\nMegtámad 1 ellenfelet 100% F-erővel és sleep-et ad neki 1 körig",
                        "Medic\nGyógyít 1 társat 120% F-erővel",
                        "",
                        "kör elején sebez 1 random ellenfélbe 60% F-erővel",
                        "")

    def SkillOne(self):
        target = self.GetTarget(False, TargetLogic.Random, 1, True)
        dmg = DMG(self.PhysicalAttack, self.Punctual, DMGDealt=self.DamageDealt)
        self.Attack([dmg], target)
        EffectsGroup(self, "Sleep", (StateEffect.Sleep, 0), Turn=1, identify="Debuff").Give(target[0])

    def SkillTwo(self):
        heal = Heal(HealType.Ability, self.PhysicalAttack*1.2, HealMultiple=self.HealMultiple)
        self.Heal(heal, self.GetTarget(True, count=1))

    def StartOfTurn(self):
        super().StartOfTurn()
        target = self.GetTarget(False, TargetLogic.Random, 1, True)
        dmg = DMG(self.PhysicalAttack*0.6, self.Punctual, DMGDealt=self.DamageDealt)
        self.Attack([dmg], target)

class Infected(BaseCharacter):
    def __init__(self):
        super().__init__(3700000, 0, 35, 70, 40, 120, 120, 80, 80, 
                        "Virus Deploy\nNöveli minden ellenfél Buff és HoT immunity-ját 40%-kal 3 körig",
                        "Parasite\nMegtámad 1 ellenfelet 100% M-erővel és a saját társaira 10%-os Life Pact-et rak 2 körig",
                        "",
                        "50%-os Mana Charge-ot kap 2 körig minden 3. körben",
                        "")
        self.counting:int = 0

    def SkillOne(self):
        effect = EffectsGroup(self, "Buff & HoT Immunity+", (BasicEffect(24336), 40), Turn=3, identify="Debuff")
        for enemy in self.GetTarget(False, ignoreTaunt=True):
            effect.Give(enemy)

    def SkillTwo(self):
        dmg = DMG(MagicalPower=self.MagicalAttack, MagicalKnowledge=self.MagicalKnowledge, DMGDealt=self.DamageDealt)
        self.Attack([dmg], self.GetTarget(False, count=1))

        effect = EffectsGroup(self, "Life Pact", (ComplexEffects.LifePact, 10), Turn=2, identify="Buff")
        for teammate in self.GetTarget(True):
            if teammate == self:
                continue
            effect.Give(teammate)

    def StartOfTurn(self):
        super().StartOfTurn()
        self.counting += 1
        if self.counting != 3:
            return

        self.counting = 0
        EffectsGroup(self, "Mana Charge", (HoTEffects.ManaCharge, 50), Turn=2, identify="HoT").Give(self)

class Believer(BaseCharacter):
    def __init__(self):
        super().__init__(2100000, 0, 15, 60, 25, 80, 100, 70, 50, 
                        "Totem\nIdézz 1db 500000 élettel rendelkező Totem-et, ami Taunt-ol 1 körig.",
                        "Totem Loving\nMinden totem után gyógyítsd az összes társad aki nem totem 60% M-erővel",
                        "",
                        "Ha egy Totemet idézel nő 20%-kal a Manaérzékenységed, de ha legyőzik a totemet, akkor a manaérzékenységed visszaesik",
                        "")

    class Totem(BaseCharacter):
        def __init__(self, master:BaseCharacter):
            super().__init__(500000, 0, 0, 0, 0)
            self.master = master
            self.master.ManaSensitive += 20

            EffectsGroup(self, "Taunt", (StateEffect.Taunt, 0), Turn=1, identify="Buff").Give(self)

        def OnSelfDead(self, attacker: BaseCharacter):
            super().OnSelfDead(attacker)
            self.master.ManaSensitive -= 20

    def SkillOne(self):
        self.Teammates.insert(0, self.Totem(self))

    def SkillTwo(self):
        count = 0
        targets:list[BaseCharacter] = []
        for teammate in self.Teammates:
            if isinstance(teammate, self.Totem):
                count += 1
            else:
                targets.append(teammate)

        heal = Heal(HealType.Ability, Magical=self.MagicalAttack*0.6*count, HealMultiple=self.HealMultiple)
        self.Heal(heal, targets)
