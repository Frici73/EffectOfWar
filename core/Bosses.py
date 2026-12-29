from .CharacterMain import *

class Chaos(BaseBoss):
    def __init__(self):
        super().__init__(20000000, 40, 40, 120, 30, 100, 150, 100, 100,
                        "Decrease\nMegtámad 1 ellenfelet annak maxéletének 20%-ával mágikusan", 
                        "Overcharged Punch\nMegtámad 2 ellenfelet kétszer 175% M-erővel és 100% F-erővel", 
                        "Charged Chaos\nMegtámad 4 ellenfelet 130% M-erővel és minden életet vesztő célpont után nő minden statja 5%-ot",
                        "Minden körben 90% eséllyel felcseréli az ellenfél két statját. Ha nem teszi akkor az egyik ellenfél Maximum életét az aktuálisra csökkenti (nem visszavonható)", 
                        "Az ellenfél frontliner hp-ja > 60%: k1 70%, k2 15%, k3 15%; Ha nem ->\n Az ellenfél átlagos maxéletének felénél több életük maradt akkor: k1 20%, k2 25%, k3 55%; Ha nem ->\n kettő ellenfél van csak életben: k1 0%, k2 80%, k3 20%; Ha nem ->\n k1 0%, k2 50%, k3 50%")

    def StartOfTurn(self):
        super().StartOfTurn()

        # unique
        target = self.GetTarget(False, TargetLogic.Random, count=1, ignoreTaunt=True)[0]
        if randint(0, 10) == 10:
            target.MaxHitPoints.Reset(target.HitPoints.Value)
        else:
            stats = ["PhysicalAttack", "PhysicalDefense", "ImmuneSystem", "Punctual", "MagicalAttack", "MagicalDefense", "ManaSensitive", "MagicalKnowledge"]
            stat1 = choice(stats)
            stat2 = choice(stats)
            while (stat1 == stat2):
                stat2 = choice(stats)
            stat1 = getattr(target, stat1)
            stat2 = getattr(target, stat2)
            stat1.Value, stat2.Value = stat2.Value, stat1.Value

        # skills
        s1 = 70
        s2 = 15
        target = self.GetTarget(False, count=1, ignoreTaunt=True)[0]
        if target.HitPoints / target.MaxHitPoints < 0.6:
            enemies = self.GetTarget(False, ignoreTaunt=True)
            hp = 0
            maxhp = 0
            for enemy in enemies:
                hp += enemy.HitPoints.Value
                maxhp += enemy.MaxHitPoints.Value
            count = len(enemies)
            hp //= count
            maxhp //= count
            if hp > maxhp//2:
                s1 = 20
                s2 = 25
            elif count <= 2:
                s1 = 0
                s2 = 80
            else:
                s1 = 0
                s2 = 50

        self.WhichSkill(s1, s2)

    def SkillOne(self):
        target = self.GetTarget(False, count=1)[0]
        dmg = DMG(MagicalPower=target.MaxHitPoints*0.2, MagicalKnowledge=self.MagicalKnowledge, DMGDealt=self.DamageDealt)
        self.Attack([dmg], [target])

    def SkillTwo(self):
        targets = self.GetTarget(False, count=2)
        dmg = DMG(self.PhysicalAttack, self.Punctual, self.MagicalAttack*1.75, self.MagicalKnowledge, self.DamageDealt, 2)
        self.Attack([dmg], targets)

    def SkillThree(self):
        targets = self.GetTarget(False)
        dmg = DMG(MagicalPower=self.MagicalAttack*1.3, MagicalKnowledge=self.MagicalKnowledge, DMGDealt=self.DamageDealt)
        count = self.Attack([dmg], targets)[1]
        EffectsGroup(self, "All stat+", (BasicEffect.ALL, 5*count), identify="Buff").Give(self)

class Fate(BaseBoss):
    def __init__(self):
        super().__init__(17500000, 0, 50, 150, 50, 100, 105, 100, 120, 
                        "Not my fate\nGyógyul 150% M-erővel",
                        "End of Life\nKap 85%-os Revenge counter-t 2 körig",
                        "Inevitable Fate\ntöröl minden (de)buffot és countert a pályán, mindegyik után 15%-al többet fog sebezni, támad 100% M erővel minden ellenfelet",
                        "Kör elején: - ha van rajta debuff: nő a mágikus és fizikai védelme 50%-ot -ha van rajta counter: nő a mágikus ereje 25%-ot -ha van rajta buff: nő a dmg dealtje 10%-ot (a kövi kör elején törlődnek a hatások) + 10% eséllyel mikor megtámadják akkor befejezteti a kört",
                        "80%+ hp: k1 10%, k2 45%, k3 45%;\n60%+ hp: k1 17%, k2 43%, k3 40%;\n40%+ hp: k1 17%, k2 50%, k3 33%;\n20%+ hp: k1 33%, k2 40%, k3 27%; 0%+: k1 garantált, k2 20%, k3 80%")

    def AfterAttacked(self, Attacker: BaseCharacter, Dmg: list[DMG]): # unique
        if randint(0, 100) < 90:
            return
        BreakTurn = True

    def StartOfTurn(self):
        super().StartOfTurn()
        BreakTurn = False

        # unique
        if any(effect.Identify == "Debuff" for effect in self.Effects):
            EffectsGroup(self, "Defense+", (BasicEffect(68), 50), Turn=1, identify="Buff").Give(self)

        if any(effect.Identify == "Buff" for effect in self.Effects):
            EffectsGroup(self, "Damage dealt+", (BasicEffect.DMGDealt, 10), Turn=1, identify="Buff").Give(self)

        if self.Counter.Has:
            EffectsGroup(self, "Magical attack+", (BasicEffect.MagicalAttack, 25), Turn=1, identify="Buff").Give(self)

        # skills
        s1 = 10
        s2 = 45
        count = 2
        hp = self.HitPoints / self.MaxHitPoints
        if hp >= 0.8:
            pass
        elif hp >= 0.6:
            s1 = 17
            s2 = 43
        elif hp >= 0.4:
            s1 = 17
            s2 = 50
        elif hp >= 0.2:
            s1 = 33
            s2 = 40
        else:
            self.SkillUse(Skill.SkillOne)
            s1 = 0
            s2 = 20
            count = 1

        self.WhichSkill(s1, s2, count)

    def SkillOne(self):
        heal = Heal(HealType.Ability, Magical=self.MagicalAttack*1.5, HealMultiple=self.HealMultiple)
        self.Heal(heal, [self])

    def SkillTwo(self):
        self.Counter.Set(2, 0.85, Type=CounterType.Revenge)

    def SkillThree(self):
        inc = 0
        for character in self.GetTarget(False, ignoreTaunt=True) + self.GetTarget(True):
            if character.Counter.Reset():
                inc += 15
            inc += character.RemoveEffect(self, Effect="Debuff")[0]
            inc += character.RemoveEffect(self, Effect="Buff")[0]
        dmg = DMG(MagicalPower=self.MagicalAttack, MagicalKnowledge=self.MagicalKnowledge, DMGDealt=self.DamageDealt+inc)
        self.Attack([dmg], self.GetTarget(False))

class Werewolf(BaseBoss):
    def __init__(self):
        super().__init__(13000000, 150, 40, 0, 40, 100, 100, 120, 100,
                        "Blood licking\nMegtámad 1 ellenfelet 100% F-erővel kétszer és gyógyul a sebzés 50%-val",
                        "Deadly bite\nMegtámad 1 ellenfelet 125% F erővel és a sebzése nő minden halott után 15%-al és minden élő után 25%-al",
                        "Claw\nMegtámad minden ellenfelet 250% F erővel",
                        "A sebzése nő 1%-ot minden elveszett % élete után",
                        "Ha minden ellenfél élete 75%+: k1 10%, k2 15%, k3 75%; Ha nem ->\n ha a saját élete kevesebb mint 40%: k1 60%, k2 30%, k3 10%; ha nem ->\n k1 30%, k2 60%, k3 10%",
                        "")
        self.HitPoints.OnChange(self.Unique)
        self.MaxHitPoints.OnChange(self.Unique)

    def Unique(self, old:int, new:int, stat:StatBlock): # unique
        change = 0
        if stat is self.HitPoints: # reference check
            change = int(new / self.MaxHitPoints * 100) - int(old / self.MaxHitPoints * 100)
        else:
            change = int(self.HitPoints / new * 100) - int(self.HitPoints / old * 100)

        self.DamageDealt += change

    def StartOfTurn(self):
        super().StartOfTurn()

        # skills
        s1 = 10
        s2 = 15
        if all(enemy.HitPoints / enemy.MaxHitPoints >= 0.75 for enemy in self.GetTarget(False, ignoreTaunt=True)):
            pass
        elif self.HitPoints / self.MaxHitPoints < 0.4:
            s1 = 60
            s2 = 30
        else:
            s1 = 30
            s2 = 60
        self.WhichSkill(s1, s2)

    def SkillOne(self):
        dmg = DMG(self.PhysicalAttack, self.Punctual, DMGDealt=self.DamageDealt, hit=2)
        heal = Heal(HealType.Lifesteal, self.Attack([dmg], self.GetTarget(False, count=1))[0])
        self.Heal(heal, [self])

    def SkillTwo(self):
        inc = sum(15 if char.Dead else 25 for char in self.Enemies+self.Teammates)
        dmg = DMG(self.PhysicalAttack*1.25, self.Punctual, DMGDealt=self.DamageDealt+inc)
        self.Attack([dmg], self.GetTarget(False, count=1))

    def SkillThree(self):
        dmg = DMG(self.PhysicalAttack*2.5, self.Punctual, DMGDealt=self.DamageDealt)
        self.Attack([dmg], self.GetTarget(False))

class Goblin(BaseBoss):
    Host:Goblin|None = None
    counter:int = 3
    def __init__(self, hp=6000000):
        super().__init__(hp, 130, 0, 0, 0, 100, 100, 175, 150,
                        "Horde\nMegtámad 1 ellenfelet 175% F erővel és a sebzése nő minden élő goblinnal 10%-ot",
                        "Oversized team\nMegtámad minden ellenfelet 100% F erővel és a sebzése nő minden célpont után 15%-al",
                        "Power of gold stealing\nGyógyít minden goblint 100% F erővel és nő az F erejük 5%-ot 5 körig",
                        "Minden harmadik körben egy új goblin jelenik meg és a játék kezdetén 4 goblin él. (ha 1 goblin él 6000000, ha kevesebb mint 4 akkor 4500000, ha 4 vagy több akkor 3000000 élettel jelennek meg)",
                        "True random (33% for every skill)",
                        "")
        if Goblin.Host == None:
            Goblin.Host = self

    def OnSelfDead(self, attacker: BaseCharacter):
        if not self is Goblin.Host:
            return
        for teammate in self.GetTarget(True):
            if isinstance(teammate, Goblin):
                Goblin.Host = teammate
                break

    def Unique(self):
        if not self is Goblin.Host:
            return

        Goblin.counter -= 1
        if Goblin.counter > 0:
            return

        Goblin.counter = 3
        goblin = sum(1 if isinstance(teammate, Goblin) else 0 for teammate in self.GetTarget(True))
        if goblin == 6:
            return

        hp:int = 6000000 if goblin == 1 else 4500000 if goblin < 4 else 3000000
        self.Teammates.append(Goblin(hp))

    def StartOfGame(self):
        for i in range(3):
            Goblin.counter = 1
            self.Unique()

    def StartOfTurn(self):
        super().StartOfTurn()
        self.Unique()
        self.WhichSkill()

    def SkillOne(self):
        inc = sum(10 if isinstance(teammate, Goblin) else 0 for teammate in self.GetTarget(True))
        dmg = DMG(self.PhysicalAttack*1.75, self.Punctual, DMGDealt=self.DamageDealt+inc)
        self.Attack([dmg], self.GetTarget(False, count=1))

    def SkillTwo(self):
        targets = self.GetTarget(False)
        dmg = DMG(self.PhysicalAttack, self.Punctual, DMGDealt=self.DamageDealt+len(targets)*15)
        self.Attack([dmg], targets)

    def SkillThree(self):
        targets = self.GetTarget(True)
        heal = Heal(HealType.Ability, self.PhysicalAttack, HealMultiple=self.HealMultiple)
        self.Heal(heal, targets)
        effect = EffectsGroup(self, "Physical Attack+", (BasicEffect.PhysicalAttack, 5), Turn=5, identify="Buff")
        for target in targets:
            effect.Give(target)

class Vampire(BaseBoss):
    def __init__(self):
        super().__init__(11000000, 60, 40, 100, 30, 120, 150, 120, 100,
                        "Cursed Bite\nMegtámad 1 ellenfelet 150% M & F erővel és nő a sebzése minden blood jelölő után ami az ellenfeleken van 15%-al",
                        "Blood Swarm\nMegtámad minden ellenfelet 100% M erővel és nő a mágiaismerete 30%-ot minden blood jelölő után ami az aktuális célponton van",
                        "Bloody Night\nKioszt minden ellenfélre 2-2 blood jelölőt 7 körig és minden most kiosztott blood jelölő után gyógyul 100% M erővel + ha a blood jelölő törlődnek akkor 1 körig adnak 5-ös Explosion hatást",
                        "Minden támadás után kap 5%-os maxélet növelő hatást végtelen körig, de törölhető",
                        "Ha minden ellenfelen legalább 3 blood jelölő van: k1 40%, k2 40%, k3 20% Ha nem ->\nHa 2 vagy kevesebb ellenfél él: k1 60%, k2 20%, k3 20% Ha nem ->\nHa kevesebb életen van mint 50%: k1 25%, k2 25%, k3 50% Ha nem ->\nminden 33%",
                        "")

    def AfterSkillUse(self, UsedSkill: Skill):
        if UsedSkill not in (Skill.SkillOne, Skill.SkillTwo):
            return

        EffectsGroup(self, "Max hitpoints+", (BasicEffect.MaxHP, 5), identify="Buff").Give(self)

    def StartOfTurn(self):
        super().StartOfTurn()

        # skills
        s1 = 40
        s2 = 40
        enemies = self.GetTarget(False, ignoreTaunt=True)
        if any(Count(enemy.Effects, "Blood") < 3 for enemy in enemies):
            pass
        elif len(enemies) <= 2:
            s1 = 60
            s2 = 20
        elif self.HitPoints / self.MaxHitPoints < 0.5:
            s1 = 25
            s2 = 25
        else:
            s1 = 33
            s2 = 33

        self.WhichSkill(s1, s2)

    def SkillOne(self):
        inc = sum(Count(enemy.Effects, "Blood") for enemy in self.GetTarget(False, ignoreTaunt=True))*15
        dmg = DMG(self.PhysicalAttack*1.5, self.Punctual, self.MagicalAttack*1.5, self.MagicalKnowledge, self.DamageDealt+inc)
        self.Attack([dmg], self.GetTarget(False, count=1))

    def SkillTwo(self):
        prev = 0
        dmg = DMG(MagicalPower=self.MagicalAttack, MagicalKnowledge=self.MagicalKnowledge, DMGDealt=self.DamageDealt)
        targets = self.GetTarget(False)
        for target in targets:
            prev = Count(target.Effects, "Blood")*30-prev
            dmg.MagicalKnowledge += prev
            self.Attack([dmg], [target])

    def SkillThree(self):
        count = 0
        effect = EffectsGroup(self, "Blood", identify="Marker", Turn=7, removable=False)
        effect.SetCallbackExpire(self.Explosion)
        for target in self.GetTarget(False, ignoreTaunt=True):
            for i in range(2):
                if effect.Give(target):
                    count += 1
        heal = Heal(HealType.Ability, Magical=self.MagicalAttack*count, HealMultiple=self.HealMultiple)
        self.Heal(heal, [self])

    def Explosion(self, owner:BaseCharacter, effect:EffectsGroup):
        EffectsGroup(self, "Explosion", (DoTEffects.Explosion, 5), Turn=1, identify="DoT").Give(owner)

class Moon(BaseBoss):
    def __init__(self):
        super().__init__(8000000, 120, 40, 140, 40, 100, 130, 100, 130,
                        "Phase of 8\nMegtámad 1 ellenfelet 150% F erővel / Megtámad 1 ellenfelet 150% M erővel / Megtámad 1 ellenfelet 140% M és F erővel",
                        "Reflected Shine\nKap 100% F erő countert 2 körig / Kap 120% M erő countert 2 körig / Kap 120% M & F erő countert 2 körig és itt + 30% Mágiaismeret & pontosság",
                        "Faint light\nMegtámad minden ellenfelet 100% F erővel /100% M erővel / 250% M&F erővel az aktuális célponton csökken a sebzés az aktuális célpont slot*15%-al",
                        "Kap 100% -os Reincarnation hatást a játék elején és még 1-szer miután 1-szer meghal, mindig mikor meghal mode-ot vált, alapból 1-esen van",
                        "Ha nincs rajta counter: k1 40% ,k2 50%, k3 10% HA van ->\nHa legalább 3 ellenfél él: k1 25%, k2 15%, k3 60% Ha nem ->\nk1 50%, k2 10% k3 40%",
                        "")
        self.Shift = Shift(3, cooldown=0)
        self.count = 2
        self.OnSelfDead(self)

    def OnSelfDead(self, attacker: BaseCharacter):
        self.count -= 1
        if self.count < 0:
            return
        EffectsGroup(self, "Reincarnation", (ComplexEffects.Reincarnation, 100), removable=False, identify="Buff").Give(self)
        self.Shift.Shift()

    def StartOfTurn(self):
        super().StartOfTurn()

        # skills
        s1 = 40
        s2 = 50
        if not self.Counter.Has:
            pass
        elif len(self.GetTarget(False, ignoreTaunt=True)) >= 3:
            s1 = 25
            s2 = 15
        else:
            s1 = 50
            s2 = 10
        self.WhichSkill(s1, s2)

    def SkillOne(self):
        dmg:DMG 
        match self.Shift.Phase:
            case 1: dmg = DMG(self.PhysicalAttack*1.5, self.Punctual, DMGDealt=self.DamageDealt)
            case 2: dmg = DMG(MagicalPower=self.MagicalAttack*1.5, MagicalKnowledge=self.MagicalKnowledge, DMGDealt=self.DamageDealt)
            case _: dmg = DMG(self.PhysicalAttack*1.4, self.Punctual, self.MagicalAttack*1.4, self.MagicalKnowledge, self.DamageDealt)

        self.Attack([dmg], self.GetTarget(False, count=1))

    def SkillTwo(self):
        if self.Shift.Phase == 1:
            self.Counter.Set(2, 0)
        elif self.Shift.Phase == 2:
            self.Counter.Set(2, 1.2, 0)
        else:
            self.Counter.Set(2, 1.2, 1.2, 30, 30)

    def SkillThree(self):
        dmg:DMG
        match self.Shift.Phase:
            case 1: dmg = DMG(self.PhysicalAttack, self.Punctual, DMGDealt=self.DamageDealt)
            case 2: dmg = DMG(MagicalPower=self.MagicalAttack, MagicalKnowledge=self.MagicalKnowledge, DMGDealt=self.DamageDealt)
            case _: dmg = DMG(self.PhysicalAttack*2.5, self.Punctual, self.MagicalAttack*2.5, self.MagicalKnowledge, self.DamageDealt)

        targets = self.GetTarget(False)
        dec = 0
        for target in targets:
            dec = target.Slot*15 - dec
            dmg.DMGDealt -= dec
            self.Attack([dmg], [target])

class Solmir(BaseBoss):
    def __init__(self):
        super().__init__(16000000, 70, 40, 150, 60, 120, 130, 100, 115,
                        "Spellbook: dark missle\nMegtámad minden ellenfelet 120% M erővel",
                        "Spellbook: gravity knife\nMegtámad 1 ellenfelet 110% F erővel és 10%-os Fall hatást tesz rá 2 körig",
                        "Spellbook: Relive\nGyógyul 100% M erővel",
                        "Játék elején 15 Manával indul (ennyi a maximum) és kör elején mindig 5-öt visszatölt. Minden védekezéskor 1-2 db-t felhasznál, hogy 10-20%-al kevesebbet sérüljön. Képesség használatkor felhasznál 1-3-at, hogy a képességeihez használt erő %-ot megnövelje 20%-al (pl 1 manáért a k3 100% helyett 120% M erővel gyógyítja",
                        "Ha a manája 10+: k1 40%, k2 30%, k3 30%, talent 5%, Ha a manája 5+: k1 20%, k2 40%, k3 40%, talent 10%, Ha a manája 0+: k1 5%, k2 45%, k3 50%, talent 80%",
                        "Beállítja a manáját 4-re (stack 2, cooldown 3)")
        self.TalentState = Talent(3, 2, 2)
        self.mana = CheckedStatBlock(15, 15)

    def StartOfTurn(self):
        super().StartOfTurn()

        self.mana += 5

        s1 = 40
        s2 = 30
        talent = 5

        if self.mana > 10:
            pass 
        elif self.mana > 5:
            s1 = 20
            s2 = 20
            talent = 10
        else:
            s1 = 5
            s2 = 45
            talent = 80

        self.CanIUseTalent(talent)
        self.WhichSkill(s1, s2)

    def Unique(self, defense=False) -> int:
        maxC:int = 2 if defense else 3
        if self.mana >= maxC:
            self.mana -= maxC
            return maxC
        elif self.mana > 0:
            self.mana -= 1
            return 1
        return 0

    def Talent(self):
        self.mana.Value = 4

    def SkillOne(self):
        dmg = DMG(MagicalPower=self.MagicalAttack*1.2+self.Unique()*20, MagicalKnowledge=self.MagicalKnowledge, DMGDealt=self.DamageDealt)
        self.Attack([dmg], self.GetTarget(False))

    def SkillTwo(self):
        dmg = DMG(self.PhysicalAttack*1.1+self.Unique()*20, self.Punctual, DMGDealt=self.DamageDealt)
        target = self.GetTarget(False, count=1)
        self.Attack([dmg], target)
        EffectsGroup(self, "Fall", (DoTEffects.Fall, 10), Turn=2, identify="DoT").Give(target[0])

    def SkillThree(self):
        heal = Heal(HealType.Ability, Magical=self.MagicalAttack+self.Unique()*20, HealMultiple=self.HealMultiple)
        self.Heal(heal, [self])

    def DefenseEND(self, Attacker: BaseCharacter, Dmg: list[DMG]):
        for i in range(len(self.DMGFromLastHits)):
            self.DMGFromLastHits[i] = int(self.DMGFromLastHits[i]*(1-self.Unique(True)))
        super().DefenseEND(Attacker, Dmg)

class Tarantula(BaseBoss):
    def __init__(self):
        super().__init__(14500000, 70, 40, 70, 40, 100, 120, 100, 120,
                        "Trapped\nMegtámadja a legkisebb életű ellenfelet 120% F&M erővel",
                        "Poisoning\nMegtámad minden ellenfelet 100% M&F erővel és mindenkinek 50%-os Poison hatást ad 2 körig",
                        "Web\nMegtámad minden ellenfelet 100% F erővel és töröl róluk minden buffot",
                        "Célpont választáshoz nem figyeli a taunt-ot, taunt-oló ellenfelekbe 50%-al többet sebez",
                        "Ha a legkisebb életű ellenfél 50%-nál kevesebb életen van: k1 60%, k2 20%, k3 20%; különben k1 10%, k2 45%, k3 45%",
                        "")

    def StartOfTurn(self):
        super().StartOfTurn()

        s1 = 60
        s2 = 20
        target = self.GetTarget(False, TargetLogic.LowestHp, ignoreTaunt=True)[0]
        if target.HitPoints / target.MaxHitPoints > 0.5:
            s1 = 10
            s2 = 45
        self.WhichSkill(s1, s2)

    def SkillOne(self):
        target = self.GetTarget(False, TargetLogic.LowestHp, ignoreTaunt=True)
        bns = 50 if target[0].Taunt else 0
        dmg = DMG(self.PhysicalAttack*1.2, self.Punctual, self.MagicalAttack*1.2, self.MagicalKnowledge, self.DamageDealt+bns)
        self.Attack([dmg], target)

    def SkillTwo(self):
        effect = EffectsGroup(self, "Poison", (DoTEffects.Poison, 50), Turn=2, identify="DoT")
        targets = self.GetTarget(False, ignoreTaunt=True)
        dmg = DMG(self.PhysicalAttack, self.Punctual, self.MagicalAttack, self.MagicalKnowledge, self.DamageDealt)
        prev = False
        for target in targets:
            if not target.Taunt and prev:
                dmg.DMGDealt -= 50
            elif target.Taunt and not prev:
                dmg.DMGDealt += 50

            self.Attack([dmg], [target])
            effect.Give(target)

    def SkillThree(self):
        dmg = DMG(self.PhysicalAttack, self.Punctual, DMGDealt=self.DamageDealt)
        for target in self.GetTarget(False, ignoreTaunt=True):
            self.Attack([dmg], [target])
            target.RemoveEffect(self, Effect="Buff")

class Phantom(BaseBoss):
    def __init__(self):
        super().__init__(25000000, 0, 50, 200, 35, 100, 70, 0, 100,
                        "Phantom Hug\nMegtámad 1 ellenfelet kétszer 100% M-erővel",
                        "Fear\nA %-osan legkisebb életű ellenfél 20%-os Fear debuffot kap 2 körig",
                        "Invisible\nBorder buffot kap 1 körig",
                        "",
                        "Ha nincs rajta Invisible képességének hatása akkor az első képessége fixen Invisible. Ha nincs egy ellenfelen se tőle Fear debuff akkor fixen ez a második képessége. A nem fixált képességei mind Phantom Hug",
                        "")

    def StartOfTurn(self):
        super().StartOfTurn()

        count = 0
        if Contains(self.Effects, StateEffect.Border, self) != None:
            count += 1
        else:
            self.SkillUse(Skill.SkillOne)
        if any(Contains(enemy.Effects, ComplexEffects.Fear, self) for enemy in self.GetTarget(False, ignoreTaunt=True)):
            count += 1
        else:
            self.SkillUse(Skill.SkillTwo)

        for i in range(count):
            self.SkillUse(Skill.SkillThree)

    def SkillOne(self):
        dmg = DMG(MagicalPower=self.MagicalAttack, MagicalKnowledge=self.MagicalKnowledge, DMGDealt=self.DamageDealt, hit=2)
        self.Attack([dmg], self.GetTarget(False, count=1))

    def SkillTwo(self):
        EffectsGroup(self, "Fear", (ComplexEffects.Fear, 20), Turn=2, identify="Debuff").Give(self.GetTarget(False, TargetLogic.LowestHpPercent, 1, ignoreTaunt=True)[0])

    def SkillThree(self):
        EffectsGroup(self, "Border", (StateEffect.Border, 0), Turn=1, identify="Buff").Give(self)

class Multiverse(BaseBoss):
    def __init__(self):
        super().__init__(15000000, 100, 35, 100, 35, 100, 100, 100, 100,
                        "The first version of you\nLemásolja a választott ellenfél első képességét",
                        "The second version of you\nLemásolja a választott ellenfél második képességét",
                        "Who I am?\nÚj ellenfelet választ a másoláshoz, random és taunt-ot ignorál (kötelezően más lesz)",
                        "Visszagyógyulja az utolsó őt ért hit 100%-át. Ha a K3-at használja véget ér a köre!",
                        "Az első körben fixen K3, amúgy 30% eséllyel k3, ha nem sorosolja azt ki, akkor k1 k2 (ebben a sorrendben)",
                        "")
        self.Bot:BaseCharacter = None # type: ignore

    def StartOfTurn(self):
        super().StartOfTurn()

        if randint(0, 100) < 30 or self.Bot == None:
            self.SkillUse(Skill.SkillThree)
        else:
            self.SkillUse(Skill.SkillOne)
            self.SkillUse(Skill.SkillTwo)

    def SkillOne(self):
        self.Bot.SkillOne()

    def SkillTwo(self):
        self.Bot.SkillTwo()

    def SkillThree(self):
        while True:
            target = self.GetTarget(False, count=1, ignoreTaunt=True)[0]
            if isinstance(target, self.Bot.__class__):
                continue

            self.Bot = target.__class__() # type: ignore
            break
