import asyncio
import time

from machine import I2C, PWM, UART, Pin

from src.state import SessionState
from src.task import TaskResult
from src.timer import Timer
from src.tmc2209 import tmc_ix, tmc_write_register
from src.ui.application import Application
from src.ui.screen import Screen
from src.ui.widgets import Button, IntegerAdjuster, Label

# device limitations
MIN_LEVEL = 1  # lowest intensity
MAX_LEVEL = 3  # highest intensity
MIN_FREQUENCY = 10  # 10Hz
MAX_FREQUENCY = 1000  # 1000Hz
MIN_CURRENT_LIMIT = 1  # IRUN 1 TMC2209
MAX_CURRENT_LIMIT = 31  # IRUN 31 TMC2209
MIN_SESSION_TIME = 0  # 0 minute minimum
MAX_SESSION_TIME = 20 * 60  # 20 minute maximum

# state
SESSION_STATE = SessionState()
SESSION_TIMER = Timer()

# addresses
TMC2209_ADDRESS = 0x00
TMC2209_REGISTER = 0x10

# hardware peripherals
TMC2209_UART = UART(1, baudrate=115200, tx=Pin(20), rx=Pin(21))
EN_PIN = Pin(17, Pin.OUT, value=1)
STEP_PWM = PWM(Pin(18), duty_u16=0)

# ui
remaining_label = Label("")
session_level_control = IntegerAdjuster(1, prefix="Level", min=MIN_LEVEL, max=MAX_LEVEL)
session_frequency_control = IntegerAdjuster(
    60, prefix="Freq", suffix="Hz", min=MIN_FREQUENCY, max=MAX_FREQUENCY, increment=10
)
APP = Application(
    I2C(
        0,
        scl=Pin(1),
        sda=Pin(0),
        freq=400_000,
    ),
    Pin(2, Pin.IN, Pin.PULL_UP),
    Pin(3, Pin.IN, Pin.PULL_UP),
    Pin(4, Pin.IN, Pin.PULL_UP),
)
SESSION_CONFIGURATION_UI = Screen()
SESSION_UI = Screen()
SESSION_CONFIGURATION_UI.add_widget(session_level_control)
SESSION_CONFIGURATION_UI.add_widget(session_frequency_control)
SESSION_CONFIGURATION_UI.add_widget(
    Button(
        "Start Session",
        callback=lambda: start_session(),
    )
)
SESSION_UI.add_widget(remaining_label)
SESSION_UI.add_widget(Button("Stop Session", callback=lambda: stop_session()))


def safe_state(error: str | None = None):
    """
    Return to a safe state of the device, with the treatment coil disabled and other peripherals reset.
    """

    EN_PIN.on()  # disable TMC2209
    STEP_PWM.deinit()
    SESSION_STATE.reset()
    SESSION_TIMER.reset()

    # display the error to the user
    error_ui = Screen()

    if error:
        error_ui.add_widget(Label(error))
    else:
        error_ui.add_widget(Label("ERR00"))

    error_ui.add_widget(Button("Return Safely", callback=lambda: default_state()))

    APP.set_active_screen(error_ui)


def default_state():
    """
    Return to a default state of the device.
    """

    EN_PIN.on()
    STEP_PWM.deinit()
    SESSION_STATE.set_device_enabled(False)
    SESSION_TIMER.reset()
    APP.set_active_screen(SESSION_CONFIGURATION_UI)


def start_session():
    """
    Start a session, configuring the session level, frequency, and time.
    """

    try:
        level = session_level_control.value()
        frequency = session_frequency_control.value()

        if MIN_LEVEL <= level <= MAX_LEVEL:
            if level == 1:
                SESSION_TIMER.set(5 * 60)
            elif level == 2:
                SESSION_TIMER.set(15 * 60)
            else:
                SESSION_TIMER.set(20 * 60)
        else:
            raise ValueError("level invalid")

        if MIN_FREQUENCY <= frequency <= MAX_FREQUENCY:
            SESSION_STATE.set_frequency(frequency)
        else:
            raise ValueError("frequency invalid")

        SESSION_STATE.set_device_enabled(True)
        STEP_PWM.freq(SESSION_STATE.frequency())
        STEP_PWM.duty_u16(32768)

        APP.set_active_screen(SESSION_UI)
    except Exception as e:
        print(e)
        safe_state("ERR01")


def stop_session():
    """
    Stop a session, returning to the default state of the device.
    """

    default_state()


def session_task() -> TaskResult:
    """
    The session task.
    """

    try:
        if SESSION_STATE.device_enabled() and not SESSION_TIMER.complete():
            # configure the TMC2209's current for this range of time
            minutes_normalized = 20 - (
                SESSION_TIMER.duration() / 60 - SESSION_TIMER.remaining() / 60
            )
            current_adj = (
                32 if minutes_normalized < 4 else round(32 / (minutes_normalized - 3))
            ) - 1

            if not (MIN_CURRENT_LIMIT <= current_adj <= MAX_CURRENT_LIMIT):
                raise ValueError("current adjustment not in range")

            config = tmc_ix(16, current_adj, 16)
            tmc_write_register(
                TMC2209_UART,
                address=TMC2209_ADDRESS,
                register=TMC2209_REGISTER,
                value=config,
            )

            EN_PIN.off()  # enable the driver

        return TaskResult.ok()
    except Exception as e:
        print(e)
        return TaskResult.err("ERR02")


def ui_task() -> TaskResult:
    """
    The user-interface drawing task.
    """

    APP.update()

    return TaskResult.ok()


def main():
    default_state()

    tasks = [session_task, ui_task]
    last = time.ticks_ms()

    while True:
        now = time.ticks_ms()

        for task in tasks:
            result = task()

            if result.is_err():
                safe_state(result.message())

        # decrement session time by 1 sec
        # we use >= because time.ticks_diff() can never return exactly 1000ms, so a small deviation of +/- 3ms is acceptable
        if time.ticks_diff(now, last) >= 1000:
            SESSION_TIMER.decrement()

            remaining_label.set_text(
                f"{SESSION_TIMER.remaining() // 60:02}:{SESSION_TIMER.remaining() % 60:02} Remaining"
            )

            last = now

        if SESSION_TIMER.complete():
            default_state()


main()
