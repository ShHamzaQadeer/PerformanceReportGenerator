from .analyzer import Analyzer
from .misc import Misc
from .writer import Writer


class Core:
    def __init__(self, app):
        self.analyzer = Analyzer(app)
        self.writer = Writer(app)
        self.misc = Misc(app)
