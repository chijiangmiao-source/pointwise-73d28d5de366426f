from .catalog import Catalog


def recover(homes, journal):
    rows = homes.read_volume()
    entries = sorted(journal.scan(), key=lambda entry: entry[0].serial)
    live = []
    for record, wave in entries:
        rows[record.key] = wave
        live.append(record)
    return Catalog(rows, live)
