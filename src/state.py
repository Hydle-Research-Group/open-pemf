class SessionState:
    """
    The session state.
    """

    def __init__(self):
        """
        Construct a new `SessionState` object.
        """
        super().__init__()

        self._device_enabled = False
        self._frequency = 60

    def reset(self):
        """
        Reset the session state.
        """

        self._device_enabled = False

    def set_device_enabled(self, enabled: bool):
        """
        Set the device enabled.

        - `enabled`: `True` if the device is enabled, else `False`
        """

        self._device_enabled = enabled

    def set_frequency(self, freq: int):
        """
        Set the session frequency (in hertz)

        - `freq`: the frequency in hertz
        """

        self._frequency = freq

    def device_enabled(self) -> bool:
        """
        Returns if the device is enabled (`True` if enabled, else `False`).
        """

        return self._device_enabled

    def frequency(self) -> int:
        """
        Returns the frequency of the session (in hertz)
        """

        return self._frequency
