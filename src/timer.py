class Timer:
    """
    A decrementing timer.
    """

    def __init__(self):
        """
        Construct a new timer.
        """
        super().__init__()

        self._duration = 0
        self._current_time = 0
        self._complete = False

    def reset(self):
        """
        Reset the timer to a default state.
        """

        self._duration = 0
        self._current_time = 0
        self._complete = False

    def set(self, sec: int):
        """
        Set the timer to a specified time in seconds.

        - `sec`: the time in seconds
        """

        self._duration = sec
        self._current_time = sec
        self._complete = False

    def decrement(self):
        """
        Decrement the set time by one second.

        If the remaining time is 0, the timer is marked as complete.
        """

        if self._current_time > 0:
            self._current_time -= 1
        else:
            self._complete = True

    def duration(self) -> int:
        """
        Returns the set duration of the timer, in seconds.
        """

        return self._duration

    def remaining(self) -> int:
        """
        Returns the remaining duration of the timer, in seconds.
        """

        return self._current_time

    def complete(self) -> bool:
        """
        Returns if the timer is complete (`True` if complete, else `False`)
        """

        return self._complete
