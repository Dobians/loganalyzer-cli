class LogPipeline:
    def __init__(self):
        self._steps = []

    def add_filter(self, predicate):
        self._steps.append(predicate)
        return self

    def run(self, entries):
        result = list(entries)
        for predicate in self._steps:
            result = [e for e in result if predicate(e)]
        return result
