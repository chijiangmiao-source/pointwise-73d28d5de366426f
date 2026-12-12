from threading import Lock


class Fold:
    def __init__(self, catalog, journal, homes):
        self.catalog = catalog
        self.journal = journal
        self.homes = homes
        self.worker = Lock()

    def step(self):
        with self.worker:
            record = self.catalog.oldest()
            if record is None:
                return
            wave = self.journal.load(record)
            self.homes.store(record.key, wave)
            self.journal.retire(record)
            self.catalog.release(record)
