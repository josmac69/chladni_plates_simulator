# Chladni Plates Simulator

A real-time, interactive 2D physics simulation of Chladni figures based on standard square plate vibrating wave equations. 

Instead of a chemically/physically heavy full 3D Discrete Element Method (DEM) engine which can be very slow to execute, this simulator relies on a fast, stochastic 2D approximation model using Python and NumPy. Particles get randomly "kicked" based on the vibration amplitude directly beneath them. As a result, the sand naturally and rapidly migrates away from the antinodes to settle into the stationary nodal lines, allowing smooth 60 FPS visualization of the Chladni patterns.

## Prerequisites

- `python3`

## How to Run

A convenient start script is provided that will automatically set up your python virtual environment, install the required dependencies (Pygame and NumPy), and run the simulation. Simply open terminal in the project directory and invoke:

```bash
./run.sh
```

## Interactive Controls

Once the simulator window is open, you can control it in real-time using the keyboard:

* **Arrow Keys (`Up`/`Down`)**: Adjust the **N** mode parameter of the standing wave equation.
* **Arrow Keys (`Left`/`Right`)**: Adjust the **M** mode parameter of the standing wave equation.
* **`W` / `S`**: Dynamically add (`W`) or remove (`S`) 1000 sand particles at a time.
* **`[` / `]`**: Adjust the simulation's physics time-step speed. Use `[` to observe things in slow-mo, and `]` to speed up the settling process.
* **`Esc`**: Quit the simulator.