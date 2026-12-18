def two_sum(values, goal):
    for left in range(len(values)):
        for right in range(left + 1, len(values)):
            if values[left] + values[right] == goal:
                return [left, right]
    return []
