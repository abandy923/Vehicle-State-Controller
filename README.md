Vehicle State Controller – Python FSM Simulation

This project implements a Python-based finite state machine (FSM) that simulates real vehicle power-mode behavior. It models ignition state transitions, driving enablement, safety interlocks, fault handling, and controlled shutdown behavior similar to an automotive ECU.

Features

Models vehicle state transitions:

OFF → ACCESSORY → RUN → DRIVE

FAULT and SHUTDOWN as recovery/error states

Battery safety interlock requires minimum voltage to enable RUN/DRIVE

Brake and door conditions are required before DRIVE is allowed

Fault triggers on unsafe behavior (low battery, door open during drive, etc.)

Reset flow allows safe recovery after FAULT state

Interactive CLI for real-time simulation and testing

Organized and readable state-transition logic

State Machine Overview
               +----------+
               |   OFF    |
               +----+-----+
                    |
                    v
         +----------------------+
         |      ACCESSORY       |
         +-----------+----------+
                     |
                     v
               +-----------+
               |    RUN    |
               +-----+-----+
                     |
                     v
                  +------+
                  |DRIVE |
                  +------+
                     |
    door opens / batt low -> FAULT
                     |
                     v
                 SHUTDOWN
                     |
                     v
                    OFF

Installation and Running the Program

Run the program:

python vehicle_controller.py


The program will launch an interactive CLI that allows you to simulate vehicle states and change conditions.

CLI Command Reference
Command	Description
power	Presses power button (OFF → ACCESSORY → RUN or RUN → OFF)
drive	Attempts to enter DRIVE state (requires brake & closed door)
stop	Exits DRIVE and returns to RUN
press_brake	Sets brake_pressed = True
release_brake	Sets brake_pressed = False
open_door	Sets door_closed = False
close_door	Sets door_closed = True
set_battery <voltage>	Sets battery voltage to specified value
fault	Injects manual FAULT state
reset	FAULT → SHUTDOWN for recovery
status	Prints current vehicle state & conditions
quit	Exits the program
Example Interaction
===== STATUS =====
State       : OFF
Battery (V) : 12.60
Brake       : False
Door closed : True
==================

> power
[STATE=ACCESSORY] Power ON -> ACCESSORY
> power
[STATE=RUN] ACCESSORY -> RUN
> press_brake
[STATE=RUN] Brake pressed = True
> drive
[STATE=DRIVE] RUN -> DRIVE
> open_door
[STATE=FAULT] Door opened in DRIVE -> FAULT
> reset
[STATE=SHUTDOWN] FAULT -> SHUTDOWN
> power
[STATE=OFF] SHUTDOWN -> OFF

What This Project Demonstrates

Finite State Machine programming and transition rules

Safety-critical system logic

Input-driven control flow

Interactive state simulation using Python

Automotive system modeling fundamentals

Possible Future Enhancements

Add speed simulation and throttle input

Log event history to a file or dashboard

Convert to a REST API using Flask/FastAPI

Build a graphical UI dashboard

Add unit tests for transition validation


