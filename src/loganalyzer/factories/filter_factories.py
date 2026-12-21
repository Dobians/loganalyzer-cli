def make_level_filter(level: str):
    target = level.upper()
    def _filter(entry):
        return entry.level.upper() == target
    return _filter


def make_endpoint_filter(prefix: str):
    def _filter(entry):
        return entry.endpoint.startswith(prefix)
    return _filter


def make_status_filter(min_status: int, max_status: int = 599):
    def _filter(entry):
        return min_status <= entry.status <= max_status
    return _filter
