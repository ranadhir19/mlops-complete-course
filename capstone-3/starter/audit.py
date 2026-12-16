"""Starter audit pack — PLANTED FAULT: reports only the count
of present items. Missing items are never named, so an
incomplete pack reads as a smaller complete one."""


def build_pack(records, required):
    present = sum(1 for item in required if records.get(item))
    return {"present": present}
