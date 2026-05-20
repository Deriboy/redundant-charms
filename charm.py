import copy
import decoration
from functools import reduce

# Charm export text format
# Skillname1,level1,skillname2,level2,skillname3,level3,armorslot1,armorslot2,armorslot3,weaponslot1,weaponslot2,weaponslot3
# Intimidator,2,Jump Master,1,,0,2,1,0,1,0,0
# Guard Up,3,Evade Window,2,Quick Sheathe,1,0,0,0,1,0,0

class Charm:

    def __init__(self,charm,isCraftable = False):
        self.skills = []
        self.skillLevels = []
        self.weaponSlots = [0,0,0]
        self.armorSlots = [0,0,0]
        self.redundant = False
        self.redundantTo : 'Charm' = None
        self.isCraftable = isCraftable

        if isinstance(charm, str):
            charmlist = str.split(charm,",")
            for i in range(0,6,2):
                if charmlist[i] != "":
                    self.skills.append(charmlist[i])
                    self.skillLevels.append(int(charmlist[i + 1]))
            self.armorSlots = list(map(int,charmlist[6:9]))
            self.weaponSlots = list(map(int,charmlist[9:12]))
            self.armorSlotCounts = [self.armorSlots.count(1),self.armorSlots.count(2),self.armorSlots.count(3)]
            self.weaponSlotCounts = [self.weaponSlots.count(1),self.weaponSlots.count(2),self.weaponSlots.count(3)]
            

    def isRedundantTo(self,otherCharm: 'Charm'):
        if self.redundant:
            return True
        if self.isCraftable:
            return False
        if otherCharm.redundant and self.equivalentTo(otherCharm):
            print("Same talisman")
            return False
        subtracted = otherCharm.subtractTalisman(self)
        for i in range(0,3):
            armorSlotDebt = subtracted.armorSlotCounts[i]
            if armorSlotDebt < 0:
                subtracted.armorSlotCounts[i] = 0
                subtracted.armorSlotCounts[i+1] += armorSlotDebt
            if subtracted.armorSlotCounts[2] < 0:
                return False
            
        for i in range(0,3):
            weaponSlotDebt = subtracted.weaponSlotCounts[i]
            if weaponSlotDebt < 0:
                subtracted.weaponSlotCounts[i] = 0
                subtracted.weaponSlotCounts[i+1] += weaponSlotDebt
            if subtracted.weaponSlotCounts[2] < 0:
                return False
            
        canFillDecos = subtracted.canFillDecosToSatisfyNegativeSkills(list(map(list,zip(subtracted.skills,subtracted.skillLevels))),subtracted.armorSlotCounts,subtracted.weaponSlotCounts)

        isRedundant = canFillDecos
        if isRedundant:
            self.redundant = True
            self.redundantTo = otherCharm
        return isRedundant

    def canFillDecosToSatisfyNegativeSkills(self,skills: list,armorSlots: list,weaponSlots: list) -> bool:
        negativeSkills = list(filter(lambda skill : skill[1] < 0,skills))
        if len(negativeSkills) == 0:
            return True
        for negativeSkill in negativeSkills:
            negativeSkillName = negativeSkill[0]
            matchingDecos = [deco for deco in decoration.allDecoList if deco.hasSkill(negativeSkillName)]
            if len(matchingDecos) == 0:
                return False
            for matchingDeco in matchingDecos:
                updatedSkills = copy.deepcopy(negativeSkills)
                updatedArmorSlots = armorSlots.copy()
                updatedWeaponSlots = weaponSlots.copy()
                if matchingDeco.armorDeco:
                    if armorSlots[matchingDeco.size-1] > 0:
                        for decoSkill in matchingDeco.skills:
                            try:
                                i = [x[0] for x in updatedSkills].index(decoSkill[0])
                                updatedSkills[i][1] += decoSkill[1]
                            except ValueError:
                                updatedSkills.append(decoSkill)
                        updatedArmorSlots[matchingDeco.size-1] -= 1
                        return self.canFillDecosToSatisfyNegativeSkills(updatedSkills,updatedArmorSlots,updatedWeaponSlots)
                            
                else:
                    if weaponSlots[matchingDeco.size-1] > 0:
                        for decoSkill in matchingDeco.skills:
                            try:
                                i = [x[0] for x in updatedSkills].index(decoSkill[0])
                                updatedSkills[i][1] += decoSkill[1]
                            except ValueError:
                                updatedSkills.append(decoSkill)
                        updatedWeaponSlots[matchingDeco.size-1] -= 1
                        return self.canFillDecosToSatisfyNegativeSkills(updatedSkills,updatedArmorSlots,updatedWeaponSlots)
            
        return False
    
    # return this - otherCharm
    def subtractTalisman(self,otherCharm: 'Charm') -> 'Charm':
        selfCopy = copy.deepcopy(self)
        for otherIndex, skill in enumerate(otherCharm.skills):
            try:
                selfIndex = selfCopy.skills.index(skill)
                selfCopy.skillLevels[selfIndex] -= otherCharm.skillLevels[otherIndex]
            except ValueError:
                selfCopy.skills.append(skill)
                selfCopy.skillLevels.append(-otherCharm.skillLevels[otherIndex])
            
        selfCopy.weaponSlotCounts = [a - b for a,b in zip(selfCopy.weaponSlotCounts,otherCharm.weaponSlotCounts)]
        selfCopy.armorSlotCounts = [a - b for a,b in zip(selfCopy.armorSlotCounts,otherCharm.armorSlotCounts)]

        selfCopy.armorSlots = None
        selfCopy.weaponSlots = None
        
        return selfCopy
    
    def equivalentTo(self,otherCharm: 'Charm') -> bool:
        subtracted = self.subtractTalisman(otherCharm)
        return all(count == 0 for count in subtracted.armorSlotCounts) and all(count == 0 for count in subtracted.weaponSlotCounts) and all(skillLevel == 0 for skillLevel in subtracted.skillLevels)
    
    def armorDecorationScore(self) -> int:
        armorDecorationScore = self.armorSlotCounts[0] * 1 + self.armorSlotCounts[1] * 2 + self.armorSlotCounts[2] * 3
        for index,skill in enumerate(self.skills):
            print(index,skill,self.skillLevels[index])
        return armorDecorationScore
    
    def weaponDecorationScore(self) -> int:
        weaponDecorationScore = self.weaponSlotCounts[0] * 1 + self.weaponSlotCounts[1] * 2 + self.weaponSlotCounts[2] * 3
        return weaponDecorationScore
    
    def __str__(self):
        out = ""
        first = True
        for i,skill in enumerate(self.skills):
            if not first:
                out = out + "\n"
            out = out + skill + "," + str(self.skillLevels[i]) 
            first = False
        out = out + "\nweapon: " + str(self.weaponSlots) + "\narmor:  " + str(self.armorSlots)
        return out
    
    def toCompactStr(self) -> str:
        out = ""
        first = True
        for i,skill in enumerate(self.skills):
            if not first:
                out = out + ", "
            out = out + skill + " " + str(self.skillLevels[i])
            first = False
        return out + ", Weapon: " + str(self.weaponSlots) + " Armor:  " + str(self.armorSlots) + ("  <Craftable>" if self.isCraftable else "")
