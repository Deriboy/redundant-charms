from charm import Charm
import itertools
import time

charmFile = open('in.txt','r')
charmList = charmFile.read()
charmFile.close()
charmList = charmList.split("\n")
charmList = list(map(lambda charmString : Charm(charmString),charmList))

craftableCharmFile = open('craftable.txt','r')
craftableCharmList = craftableCharmFile.read()
craftableCharmFile.close()
craftableCharmList = craftableCharmList.split("\n")

charmList.extend(list(map(lambda charmString : Charm(charmString,True),craftableCharmList)))

def findAllRedundantCharms():
    permutations = list(itertools.permutations(charmList,2))

    listLength = len(permutations)
    i = 0
    for charm1, charm2 in permutations:
        charm1.isRedundantTo(charm2)
        if (i % 10000) == 0:
            print(str(i) + "/" + str(listLength))
        i += 1
        
    redundantCharms = [charm for charm in charmList if charm.redundant]
    redundantCharms.sort(key=lambda charm : charm.skills[0] + str(charm.skillLevels[0]))

    print("Redundant Charms:", len(redundantCharms))
    for redundantCharm in redundantCharms:
        print(redundantCharm.toCompactStr() + " -> " + redundantCharm.redundantTo.toCompactStr() + " --- " + str(redundantCharm.armorDecorationScore()) + "," + str(redundantCharm.weaponDecorationScore()))

def testsIsRedundant():
    charm1 = "Fire Attack,1,Flinch Free,3,,0,1,1,0,0,0,0"
    charm2 = "Fire Attack,1,Flinch Free,3,,0,1,1,0,0,0,0"
    assert(Charm(charm1).isRedundantTo(Charm(charm2)))
    assert(Charm(charm2).isRedundantTo(Charm(charm1)))

    charm1 = "Fire Attack,1,Flinch Free,3,,0,1,1,0,1,0,0"
    charm2 = "Fire Attack,1,Flinch Free,3,,0,1,1,0,0,0,0"
    assert(not Charm(charm1).isRedundantTo(Charm(charm2)))
    assert(Charm(charm2).isRedundantTo(Charm(charm1)))

    charm1 = "Fire Attack,1,Flinch Free,3,,0,1,1,0,0,0,0"
    charm2 = "Fire Attack,1,Flinch Free,2,,0,1,1,1,0,0,0"
    assert(Charm(charm1).isRedundantTo(Charm(charm2)))
    assert(not Charm(charm2).isRedundantTo(Charm(charm1)))

testsIsRedundant()
start = time.time()
findAllRedundantCharms()
end = time.time()
print("Time: ", "%2.2fs" % (end - start))