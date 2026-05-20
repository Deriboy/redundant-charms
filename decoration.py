decoFile = open('decorations.txt','r')
allDecoList = decoFile.read()
decoFile.close()
allDecoList = allDecoList.split("\n")

class Decoration:
    def __init__(self,decoString: str):
        decoList = decoString.split(",")
        self.armorDeco = True if (decoList[0] == "armor") else False
        self.size = int(decoList[1])
        self.skills = []
        for i in range(2,6,2):
            if i >= len(decoList):
                break
            self.skills.append([decoList[i],int(decoList[i+1])])

    def __str__(self):
        return "isArmor: " + str(self.armorDeco) + "\nsize: " + str(self.size) + "\nskills: " + str(self.skills)
    
    def hasSkill(self,skill: str) -> bool:
        return skill in [s[0] for s in self.skills]
        
allDecoList = list(map(lambda s : Decoration(s),allDecoList))