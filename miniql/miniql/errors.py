class MiniQLError(Exception):
    def __init__(self, category, message, line=0, col=0):
        self.category = category
        self.message = message
        self.line = line
        self.col = col
        super().__init__(str(self))

    def __str__(self):
        pos = f" (line {self.line}, column {self.col})" if self.line else ""
        return f"{self.category}: {self.message}{pos}"
