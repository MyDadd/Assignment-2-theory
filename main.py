"""
Warehouse Sorting Robot Simulation
===================================
Entry point. Runs the full simulation with live matplotlib visualization.

Usage:
    python main.py                # default 8 packages
    python main.py --packages 12  # custom number of packages
    python main.py --no-viz       # terminal-only, no matplotlib window
"""

import argparse
import time
import sys

from environment.warehouse import build_grid, get_bin_positions, spawn_package, CONVEYOR_POS
from environment.package import DESTINATIONS
from agent.robot import Robot
from metrics.tracker import Tracker


# ─── Visualization setup ────────────────────────────────────────────────────

def make_display(grid, bin_positions):
    """Initialise matplotlib figure. Returns (fig, ax, img_handle, text_handle)."""
    import matplotlib.pyplot as plt
    import matplotlib.patches as mpatches
    import numpy as np

    rows = len(grid)
    cols = len(grid[0])

    fig, ax = plt.subplots(figsize=(10, 7))
    ax.set_title("Warehouse Sorting Robot — Live Simulation", fontsize=13, pad=12)
    ax.set_xlim(-0.5, cols - 0.5)
    ax.set_ylim(-0.5, rows - 0.5)
    ax.set_aspect("equal")
    ax.invert_yaxis()
    ax.set_xticks(range(cols))
    ax.set_yticks(range(rows))
    ax.grid(True, color="lightgrey", linewidth=0.5)

    # Draw static elements
    bin_colors = {"A": "#4CAF50", "B": "#2196F3", "C": "#FF9800", "D": "#9C27B0"}

    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == 1:
                ax.add_patch(mpatches.FancyBboxPatch(
                    (c - 0.45, r - 0.45), 0.9, 0.9,
                    boxstyle="round,pad=0.05",
                    facecolor="#607D8B", edgecolor="white", linewidth=0.5
                ))

    # Conveyor marker
    cr, cc = CONVEYOR_POS
    ax.add_patch(mpatches.FancyBboxPatch(
        (cc - 0.45, cr - 0.45), 0.9, 0.9,
        boxstyle="round,pad=0.05",
        facecolor="#FFD54F", edgecolor="orange", linewidth=1.5
    ))
    ax.text(cc, cr, "IN", ha="center", va="center", fontsize=7, fontweight="bold", color="#5D4037")

    # Bin markers
    for label, (br, bc) in bin_positions.items():
        ax.add_patch(mpatches.FancyBboxPatch(
            (bc - 0.45, br - 0.45), 0.9, 0.9,
            boxstyle="round,pad=0.05",
            facecolor=bin_colors[label], edgecolor="white", linewidth=1
        ))
        ax.text(bc, br, label, ha="center", va="center", fontsize=10,
                fontweight="bold", color="white")

    # Robot marker (will be updated each step)
    robot_patch = mpatches.FancyBboxPatch(
        (cc - 0.35, cr - 0.35), 0.7, 0.7,
        boxstyle="round,pad=0.05",
        facecolor="#F44336", edgecolor="darkred", linewidth=1.5,
        zorder=5
    )
    ax.add_patch(robot_patch)

    # Status text
    status_text = ax.text(
        0, rows + 0.3, "", fontsize=9, color="#212121",
        verticalalignment="bottom"
    )

    # Legend
    legend_elements = [
        mpatches.Patch(facecolor="#FFD54F", edgecolor="orange", label="Conveyor (IN)"),
        mpatches.Patch(facecolor="#607D8B", label="Shelf"),
        mpatches.Patch(facecolor="#F44336", edgecolor="darkred", label="Robot"),
    ] + [
        mpatches.Patch(facecolor=bin_colors[l], label=f"Bin {l}")
        for l in sorted(bin_colors)
    ]
    ax.legend(handles=legend_elements, loc="upper right", fontsize=7.5,
              framealpha=0.85, ncol=2)

    plt.tight_layout()
    plt.ion()
    plt.show()

    return fig, ax, robot_patch, status_text


def update_display(fig, robot_patch, status_text, robot, delivery_num, total, pause=0.08):
    """Move the robot patch and refresh the figure."""
    r, c = robot.position
    
    # FancyBboxPatch requires setting x and y individually
    robot_patch.set_x(c - 0.35)
    robot_patch.set_y(r - 0.35)
    
    holding_str = f"carrying [{robot.holding.label}]" if robot.holding else "empty"
    status_text.set_text(
        f"Delivery {delivery_num}/{total}  |  Position: {robot.position}  |  {holding_str}"
    )
    fig.canvas.draw()
    fig.canvas.flush_events()
    time.sleep(pause)


# ─── Main ───────────────────────────────────────────────────────────────────

def run(num_packages: int, visualize: bool):
    print(f"\nWarehouse Sorting Robot Simulation")
    print(f"Packages to deliver: {num_packages}")
    print(f"Visualization: {'ON' if visualize else 'OFF'}\n")

    grid = build_grid()
    bin_positions = get_bin_positions()
    robot = Robot(grid, bin_positions)
    tracker = Tracker()

    # Spawn all packages upfront
    packages = [spawn_package() for _ in range(num_packages)]
    print("Package queue:", [p.label for p in packages])

    if visualize:
        fig, ax, robot_patch, status_text = make_display(grid, bin_positions)

    for i, package in enumerate(packages, 1):
        print(f"  Delivering package {i}/{num_packages}: label={package.label} → bin at {package.destination}")

        if visualize:
            callback = lambda r, i=i: update_display(fig, robot_patch, status_text, r, i, num_packages)
        else:
            callback = None

        result = robot.deliver(package, callback=callback)
        tracker.record(result)

    tracker.report()

    if visualize:
        import matplotlib.pyplot as plt
        plt.ioff()
        plt.title("Simulation Complete — Close window to exit")
        plt.show()


def main():
    parser = argparse.ArgumentParser(description="Warehouse Sorting Robot Simulation")
    parser.add_argument("--packages", type=int, default=8,
                        help="Number of packages to sort (default: 8)")
    parser.add_argument("--no-viz", action="store_true",
                        help="Disable matplotlib visualization (terminal output only)")
    args = parser.parse_args()

    try:
        run(num_packages=args.packages, visualize=not args.no_viz)
    except KeyboardInterrupt:
        print("\nSimulation interrupted.")
        sys.exit(0)


if __name__ == "__main__":
    main()
