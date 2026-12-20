class PTT:
    def __init__(self):
        self.active=False
        self.enhanced=True
    def select(self, raw, enhanced):
        if not self.active: return None
        return enhanced if self.enhanced else raw
