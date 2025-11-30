from __future__ import annotations
from enum import Enum, auto
from dataclasses import dataclass
from typing import Optional


class VehicleState(Enum):
    OFF = auto()
    ACCESSORY = auto()
    RUN = auto()
    DRIVE = auto()
    FAULT = auto()
    SHUTDOWN = auto()


BATTERY_MIN_FOR_RUN = 11.0  # volts


@dataclass
class VehicleConditions:
    battery_voltage: float = 12.6
    brake_pressed: bool = False
    door_closed: bool = True


class VehicleController:
    """
    Vehicle State Controller - ASCII Safe Version
    Finite State Machine (FSM) for simulating real vehicle behavior.

    OFF -> ACCESSORY -> RUN -> DRIVE
    FAULT, SHUTDOWN handle error/reset behavior.
    """

    def __init__(self):
        self.state = VehicleState.OFF
        self.conditions = VehicleConditions()

    # ---------------- helpers ----------------

    def log(self, msg: str):
        print("[STATE=%s] %s" % (self.state.name, msg))

    def _battery_ok(self):
        return self.conditions.battery_voltage >= BATTERY_MIN_FOR_RUN

    # ---------------- main controls ----------------

    def press_power_button(self):
        if self.state == VehicleState.OFF:
            if self._battery_ok():
                self.state = VehicleState.ACCESSORY
                self.log("Power ON -> ACCESSORY (battery OK)")
            else:
                self.state = VehicleState.FAULT
                self.log("Battery low. Entering FAULT.")
        elif self.state == VehicleState.ACCESSORY:
            if self._battery_ok():
                self.state = VehicleState.RUN
                self.log("ACCESSORY -> RUN (systems online)")
            else:
                self.state = VehicleState.FAULT
                self.log("Battery too low to RUN. FAULT thrown.")
        elif self.state == VehicleState.RUN:
            self.state = VehicleState.OFF
            self.log("RUN -> OFF (vehicle powered down)")
        elif self.state == VehicleState.DRIVE:
            self.log("Cannot power off while in DRIVE. Use stop() first.")
        elif self.state == VehicleState.FAULT:
            self.log("FAULT state. Use reset() to exit.")
        elif self.state == VehicleState.SHUTDOWN:
            self.state = VehicleState.OFF
            self.log("SHUTDOWN -> OFF (system reset complete)")

    def request_drive(self):
        if self.state != VehicleState.RUN:
            self.log("Can only DRIVE from RUN state.")
            return

        if not self.conditions.door_closed:
            self.log("Cannot DRIVE: door is open.")
            return
        if not self.conditions.brake_pressed:
            self.log("Cannot DRIVE: brake not pressed.")
            return
        if not self._battery_ok():
            self.state = VehicleState.FAULT
            self.log("Battery low. Entering FAULT.")
            return

        self.state = VehicleState.DRIVE
        self.log("RUN -> DRIVE (vehicle moving)")

    def stop(self):
        if self.state == VehicleState.DRIVE:
            self.state = VehicleState.RUN
            self.log("DRIVE -> RUN (vehicle stopped)")
        else:
            self.log("stop() only valid from DRIVE")

    def inject_fault(self, reason: Optional[str] = None):
        self.state = VehicleState.FAULT
        self.log("FAULT injected: %s" % (reason if reason else "unknown"))

    def reset(self):
        if self.state == VehicleState.FAULT:
            self.state = VehicleState.SHUTDOWN
            self.log("FAULT -> SHUTDOWN (reset required)")
        else:
            self.log("reset() only valid from FAULT")

    # ---------------- conditions ----------------

    def set_battery_voltage(self, val: float):
        self.conditions.battery_voltage = val
        self.log("Battery = %.2fV" % val)

        if self.state in (VehicleState.RUN, VehicleState.DRIVE) and not self._battery_ok():
            self.state = VehicleState.FAULT
            self.log("Battery dropped too low. FAULT triggered.")

    def set_brake_pressed(self, pressed: bool):
        self.conditions.brake_pressed = pressed
        self.log("Brake pressed = %s" % pressed)

    def set_door_closed(self, closed: bool):
        self.conditions.door_closed = closed
        self.log("Door closed = %s" % closed)

        # Safety: door opening during DRIVE causes FAULT
        if self.state == VehicleState.DRIVE and not closed:
            self.state = VehicleState.FAULT
            self.log("Door opened in DRIVE -> FAULT")

    # ---------------- status ----------------

    def status(self):
        print("===== STATUS =====")
        print("State       :", self.state.name)
        print("Battery (V) :", "%.2f" % self.conditions.battery_voltage)
        print("Brake       :", self.conditions.brake_pressed)
        print("Door closed :", self.conditions.door_closed)
        print("==================")


# ---------------- CLI ----------------

def print_help():
    print("""
Commands:
  power                 - press power button
  drive                 - request DRIVE mode
  stop                  - exit DRIVE -> RUN
  press_brake           - brake_pressed = True
  release_brake         - brake_pressed = False
  open_door             - door_closed = False
  close_door            - door_closed = True
  set_battery <voltage> - set battery voltage
  fault                 - inject FAULT
  reset                 - FAULT -> SHUTDOWN
  status                - show state
  quit                  - exit program
""")


def cli_loop():
    v = VehicleController()
    print("Vehicle State Controller (ASCII Version)")
    v.status()
    print_help()

    while True:
        cmd = input("> ").strip().lower().split()
        if not cmd:
            continue

        if cmd[0] == "quit":
            break
        elif cmd[0] == "power":
            v.press_power_button()
        elif cmd[0] == "drive":
            v.request_drive()
        elif cmd[0] == "stop":
            v.stop()
        elif cmd[0] == "press_brake":
            v.set_brake_pressed(True)
        elif cmd[0] == "release_brake":
            v.set_brake_pressed(False)
        elif cmd[0] == "open_door":
            v.set_door_closed(False)
        elif cmd[0] == "close_door":
            v.set_door_closed(True)
        elif cmd[0] == "set_battery" and len(cmd) == 2:
            v.set_battery_voltage(float(cmd[1]))
        elif cmd[0] == "fault":
            v.inject_fault("manual fault")
        elif cmd[0] == "reset":
            v.reset()
        elif cmd[0] == "status":
            v.status()
        else:
            print("Unknown command. Type 'status' or 'help'.")


if __name__ == "__main__":
    cli_loop()


