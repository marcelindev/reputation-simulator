# Copyright 2023 Phillip Keldenich (TU Braunschweig); Sebastian Wild (University of Liverpool)
#
# Permission is hereby granted, free of charge, to any person obtaining a copy of this software 
# and associated documentation files (the “Software”), to deal in the Software without restriction,
# including without limitation the rights to use, copy, modify, merge, publish, distribute,
# sublicense, and/or sell copies of the Software, and to permit persons to whom the Software 
# is furnished to do so, subject to the following conditions:
#
# The above copyright notice and this permission notice shall be included in all copies or 
# substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED “AS IS”, WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING 
# BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND 
# NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, 
# DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, 
# OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.

# Strategy types for each player
# (plain constants / names for the indices)
allDefect = 1
allCooperate = 2
mafia = 3
saferep = 4
republicans = saferep
republicans2 = 5
democrats = 6
democrats2 = 7
kandori1 = 8
kandori2 = 9
kandori3 = 10
kandori8 = 11
kandori9 = 12
kandoriInitiallyGood = 13
safedirep = 14
safedirep2 = 15
smartMafia = 16
mafia2 = 17
# Discriminators judged by the "Leading Eight" norms (see leading_eight.py).
# IDs must stay contiguous: gui.py uses strategy IDs as colormap indices.
leading1 = 18  # Standing
leading2 = 19  # Consistent standing
leading3 = 20  # Simple standing
leading4 = 21
leading5 = 22
leading6 = 23  # Stern judging
leading7 = 24  # Strict standing / Staying
leading8 = 25  # Judging

# Define screen names for the strategies
strategyName = {
    allDefect: "AllD",
    mafia: "Mafia",
    saferep: "GandhiB",
    kandori1: "Kandori1",
    kandori2: "Kandori2",
    kandori3: "Kandori3",
    kandori8: "Kandori8",
    kandori9: "Kandori9",
    allCooperate: "AllC",
    democrats: "GandhiG",
    democrats2: "GandhiG2",
    republicans2: "GandhiB2",
    kandoriInitiallyGood: "Kandori(InitiallyGood)",
    safedirep: "Gandhi++",
    safedirep2: "Gandhi++2",
    smartMafia: "SmartMafia",
    mafia2: "Mafia2",
    leading1: "Leading1",
    leading2: "Leading2",
    leading3: "Leading3",
    leading4: "Leading4",
    leading5: "Leading5",
    leading6: "Leading6",
    leading7: "Leading7",
    leading8: "Leading8",
}

# Strategies for which to insert scenarios automatically, and their names
scenarioStrategyNames = {
    allDefect: "allD",
    allCooperate: "allC",
    saferep: "Gandhi",
    kandori1: "kandori1",
    kandori2: "kandori2",
    kandori3: "kandori3",
    kandori8: "kandori8",
    kandori9: "kandori9",
    democrats: "GandhiG",
    republicans: "GandhiB",
    kandoriInitiallyGood: "KandoriInitiallyGood",
    safedirep: "Gandhi++",
    smartMafia: "smartMafia",
    leading1: "Leading1",
    leading2: "Leading2",
    leading3: "Leading3",
    leading4: "Leading4",
    leading5: "Leading5",
    leading6: "Leading6",
    leading7: "Leading7",
    leading8: "Leading8",
}

# Define colors for the strategies
strategyColorMap = {
    "all-different": {
        allDefect: "r",
        mafia: "k",
        mafia2: "k",
        saferep: "#800000",
        kandori1: "#800080",
        kandori2: "#A64DA6",
        kandori3: "#8F00B2",
        kandori8: "#FF00FF",
        kandori9: "#FF80FF",
        allCooperate: "#3366FF",
        democrats: "#000099",
        democrats2: "#6666C2",
        republicans2: "#B36666",
        kandoriInitiallyGood: "#DBB8DB",
        safedirep: "#006600",
        safedirep2: "#66A366",
        smartMafia: "#FF6600",
    },
    "all-disc-yellow": {
        allDefect: "r",
        mafia: "k",
        mafia2: "k",
        saferep: "#FFFF00",
        kandori1: "#FFFF00",
        kandori2: "#FFFF00",
        kandori3: "#FFFF00",
        kandori8: "#FFFF00",
        kandori9: "#FFFF00",
        allCooperate: "b",
        democrats: "#FFFF00",
        democrats2: "#FFFF00",
        republicans2: "#FFFF00",
        kandoriInitiallyGood: "#FFFF00",
        safedirep: "#FFFF00",
        safedirep2: "#FFFF00",
        smartMafia: "#FF6600",
    },
    "nature": {
        allDefect: "#ff9900",
        allCooperate: "#9eff66",
        republicans: "#cc0000",
        republicans2: "#ff3333",
        democrats: "#000099",
        democrats2: "#800000",
        safedirep: "#9900cc",
        safedirep2: "#cc33ff",
        mafia: "#000000",
        mafia2: "#333333",
        smartMafia: "#666666",
	    kandori1: "#800080",
        kandori2: "#A64DA6",
        kandori3: "#8F00B2",
        kandori8: "#FF00FF",
        kandori9: "#FF80FF",
        kandoriInitiallyGood: "#DBB8DB",
    },
}

# Every strategy needs a color in every scheme (see gui.py colormap)
_leadingEightColors = {
    leading1: "#00CCCC",
    leading2: "#006666",
    leading3: "#808000",
    leading4: "#CCCC66",
    leading5: "#996633",
    leading6: "#D2A679",
    leading7: "#FF3399",
    leading8: "#99CCFF",
}
strategyColorMap["all-different"].update(_leadingEightColors)
strategyColorMap["nature"].update(_leadingEightColors)
strategyColorMap["all-disc-yellow"].update(
    {strategy: "#FFFF00" for strategy in _leadingEightColors}
)

numberOfDifferentStrategies = len(strategyName.keys())

discriminatorStrategies = [
    kandori1,
    kandori2,
    kandori3,
    kandori8,
    kandori9,
    saferep,
    democrats,
    democrats2,
    republicans2,
    mafia,
    mafia2,
    kandoriInitiallyGood,
    safedirep,
    safedirep2,
    smartMafia,
    leading1,
    leading2,
    leading3,
    leading4,
    leading5,
    leading6,
    leading7,
    leading8,
]
