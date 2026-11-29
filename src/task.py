class TaskResult:
    """
    A task result.
    """

    OK = 1
    ERROR = 2

    def __init__(self, state: int, err: str | None = None):
        """
        Construct a new task result.

        - `state`: the state of the task
        - `err`: the error message (if any)
        """

        super().__init__()

        self._state = state
        self._err = err

    @classmethod
    def ok(self) -> TaskResult:
        """
        The task is stable (ok)
        """

        return TaskResult(TaskResult.OK)

    @classmethod
    def err(self, msg: str) -> TaskResult:
        """
        The task is failing (error or fault)
        """

        return TaskResult(TaskResult.OK, err=msg)

    def is_ok(self) -> bool:
        """
        Returns if the task is stable.
        """

        return self._state == TaskResult.OK

    def is_err(self) -> bool:
        """
        Returns if the task is failing or faulting.
        """

        return self._state == TaskResult.ERROR

    def message(self) -> str | None:
        """
        Returns the message of the task's error (if any)
        """

        return self._err
