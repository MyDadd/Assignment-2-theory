"""
Package entity for the warehouse simulation.
Each package has a label (category) and a destination bin.
"""

DESTINATIONS = {
    "A": (1, 9),
    "B": (3, 9),
    "C": (5, 9),
    "D": (7, 9),
}


class Package:
    def __init__(self, label: str):
        if label not in DESTINATIONS:
            raise ValueError(f"Unknown package label '{label}'. Must be one of {list(DESTINATIONS.keys())}.")
        self.label = label
        self.destination = DESTINATIONS[label]

    def __repr__(self):
        return f"Package(label={self.label}, dest={self.destination})"
