previous_state = {}

def has_changed(key, new_status):
    old_status = previous_state.get(key)

    if old_status != new_status:
        previous_state[key] = new_status
        return True

    return False