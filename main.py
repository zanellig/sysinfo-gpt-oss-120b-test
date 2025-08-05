#!/usr/bin/env python3
"""
system_info_gui.py
------------------

A small cross‑platform utility that shows a window with a
comprehensive snapshot of the host’s hardware & OS information.

Features
~~~~~~~~
* OS name, version, architecture, boot time
* CPU – cores, frequencies, per‑core usage
* Memory – total, used, available, swap
* Disk – each partition (size, usage) and overall I/O counters
* Network – interface addresses, MACs, status, I/O stats
* (If available) temperature sensors
* Refresh button to re‑query the data
* Scrollable text widget for easy navigation

Dependencies
~~~~~~~~~~~~
* Python 3.6+ (Tkinter is bundled with the standard library)
* psutil   – install with  `pip install psutil`

Run
~~~
    python3 system_info_gui.py
"""

# ----------------------------------------------------------------------
# Imports
# ----------------------------------------------------------------------
import platform
import datetime
import socket
import sys
import subprocess
import tkinter as tk
from tkinter import scrolledtext

# ----------------------------------------------------------------------
# Helper – nice byte size formatting
# ----------------------------------------------------------------------
def get_size(num_bytes: int, suffix: str = "B") -> str:
    """
    Convert a number of bytes to a human‑readable string.
    Example: 1253656 → '1.20 MB'
    """
    factor = 1024
    for unit in ("", "K", "M", "G", "T", "P", "E", "Z"):
        if abs(num_bytes) < factor:
            return f"{num_bytes:.2f}{unit}{suffix}"
        num_bytes /= factor
    return f"{num_bytes:.2f}Y{suffix}"


# ----------------------------------------------------------------------
# Gathering system information
# ----------------------------------------------------------------------
def collect_system_info() -> str:
    """Return a multi‑line string with the most relevant system data."""
    info_lines = []

    # -------------------  OS / Platform -------------------
    uname = platform.uname()
    info_lines.append("=== Operating System ===")
    info_lines.append(f"System:    {uname.system}")
    info_lines.append(f"Node name: {uname.node}")
    info_lines.append(f"Release:   {uname.release}")
    info_lines.append(f"Version:   {uname.version}")
    info_lines.append(f"Machine:   {uname.machine}")
    info_lines.append(f"Processor: {uname.processor}")
    info_lines.append("")

    # -------------------  Boot time -------------------
    try:
        boot_ts = psutil.boot_time()
        boot_time = datetime.datetime.fromtimestamp(boot_ts)
        info_lines.append(f"Boot Time: {boot_time:%Y-%m-%d %H:%M:%S}")
    except Exception:
        info_lines.append("Boot Time: <unavailable>")
    info_lines.append("")

    # -------------------  CPU -------------------
    info_lines.append("=== CPU ===")
    info_lines.append(f"Physical cores:   {psutil.cpu_count(logical=False)}")
    info_lines.append(f"Total cores:      {psutil.cpu_count(logical=True)}")
    try:
        cpufreq = psutil.cpu_freq()
        info_lines.append(f"Max Frequency:    {cpufreq.max:.2f} MHz")
        info_lines.append(f"Min Frequency:    {cpufreq.min:.2f} MHz")
        info_lines.append(f"Current Frequency:{cpufreq.current:.2f} MHz")
    except Exception:
        info_lines.append("CPU frequency information unavailable")
    # per‑core usage (requires a short interval)
    info_lines.append("CPU usage per core:")
    for i, pct in enumerate(psutil.cpu_percent(percpu=True, interval=1)):
        info_lines.append(f"    Core {i:<2}: {pct:>5}%")
    info_lines.append(f"Total CPU usage: {psutil.cpu_percent()}%")
    info_lines.append("")

    # -------------------  Memory -------------------
    info_lines.append("=== Memory ===")
    svmem = psutil.virtual_memory()
    info_lines.append(f"Total:     {get_size(svmem.total)}")
    info_lines.append(f"Available: {get_size(svmem.available)}")
    info_lines.append(f"Used:      {get_size(svmem.used)}")
    info_lines.append(f"Percentage:{svmem.percent}%")
    # Swap
    swap = psutil.swap_memory()
    info_lines.append("Swap:")
    info_lines.append(f"    Total:     {get_size(swap.total)}")
    info_lines.append(f"    Free:      {get_size(swap.free)}")
    info_lines.append(f"    Used:      {get_size(swap.used)}")
    info_lines.append(f"    Percentage:{swap.percent}%")
    info_lines.append("")

    # -------------------  Disk -------------------
    info_lines.append("=== Disk Partitions ===")
    partitions = psutil.disk_partitions(all=False)
    for part in partitions:
        info_lines.append(f"Device: {part.device}")
        info_lines.append(f"  Mountpoint: {part.mountpoint}")
        info_lines.append(f"  File system type: {part.fstype}")
        try:
            usage = psutil.disk_usage(part.mountpoint)
        except PermissionError:
            info_lines.append("  Permission denied while accessing the partition")
            continue
        info_lines.append(f"  Total Size: {get_size(usage.total)}")
        info_lines.append(f"  Used:       {get_size(usage.used)}")
        info_lines.append(f"  Free:       {get_size(usage.free)}")
        info_lines.append(f"  Percentage: {usage.percent}%")
    info_lines.append("")
    # Disk I/O
    disk_io = psutil.disk_io_counters()
    info_lines.append("=== Disk I/O ===")
    info_lines.append(f"Read:  {get_size(disk_io.read_bytes)}")
    info_lines.append(f"Write: {get_size(disk_io.write_bytes)}")
    info_lines.append("")

    # -------------------  Network -------------------
    info_lines.append("=== Network Interfaces ===")
    if_addrs = psutil.net_if_addrs()
    if_stats = psutil.net_if_stats()
    for iface_name, iface_addrs in if_addrs.items():
        info_lines.append(f"Interface: {iface_name}")
        # Addresses
        for addr in iface_addrs:
                if addr.family == socket.AF_INET:
                    info_lines.append(f"  IPv4 Address : {addr.address}")
                    info_lines.append(f"  Netmask      : {addr.netmask}")
                    info_lines.append(f"  Broadcast IP: {addr.broadcast}")
                elif addr.family == socket.AF_INET6:
                    info_lines.append(f"  IPv6 Address : {addr.address}")
                    info_lines.append(f"  Netmask      : {addr.netmask}")
                    info_lines.append(f"  Broadcast IP: {addr.broadcast}")
                # Linux – MAC address uses AF_PACKET; Windows – uses AF_LINK
                elif hasattr(socket, "AF_PACKET") and addr.family == socket.AF_PACKET:
                    info_lines.append(f"  MAC Address   : {addr.address}")
                    info_lines.append(f"  Netmask       : {addr.netmask}")
                    info_lines.append(f"  Broadcast MAC: {addr.broadcast}")
                elif hasattr(socket, "AF_LINK") and addr.family == socket.AF_LINK:
                    info_lines.append(f"  MAC Address   : {addr.address}")
                    info_lines.append(f"  Netmask       : {addr.netmask}")
                    info_lines.append(f"  Broadcast MAC: {addr.broadcast}")
        # Interface stats
        stats = if_stats.get(iface_name)
        if stats:
            info_lines.append(f"  Is Up: {stats.isup}")
            info_lines.append(f"  MTU  : {stats.mtu}")
            # speed may be 0 if unknown (common on virtual adapters)
            info_lines.append(f"  Speed: {stats.speed} Mbps")
            info_lines.append(f"  Duplex: {stats.duplex}")
        info_lines.append("")
    # Network I/O counters
    net_io = psutil.net_io_counters()
    info_lines.append("=== Network I/O ===")
    info_lines.append(f"Bytes sent:   {get_size(net_io.bytes_sent)}")
    info_lines.append(f"Bytes recv:   {get_size(net_io.bytes_recv)}")
    info_lines.append(f"Packets sent: {net_io.packets_sent}")
    info_lines.append(f"Packets recv: {net_io.packets_recv}")
    info_lines.append("")

    # -------------------  Sensors (Temp) -------------------
    if hasattr(psutil, "sensors_temperatures"):
        try:
            temps = psutil.sensors_temperatures()
        except Exception:
            temps = {}
        if temps:
            info_lines.append("=== Temperatures ===")
            for name, entries in temps.items():
                info_lines.append(f"-- {name} --")
                for entry in entries:
                    label = entry.label or name
                    cur = f"{entry.current:.1f}°C"
                    high = f"{entry.high:.1f}°C" if entry.high else "N/A"
                    crit = f"{entry.critical:.1f}°C" if entry.critical else "N/A"
                    info_lines.append(f"    {label}: {cur} (high={high}, critical={crit})")
        else:
            info_lines.append("=== Temperatures ===")
            info_lines.append("    No temperature sensors found or unsupported on this platform.")
        info_lines.append("")
    else:
        info_lines.append("=== Temperatures ===")
        info_lines.append("    psutil on this platform does not expose temperature sensors.")
        info_lines.append("")

    return "\n".join(info_lines)


# ----------------------------------------------------------------------
# GUI code
# ----------------------------------------------------------------------
def _refresh_text(widget: scrolledtext.ScrolledText) -> None:
    """Clear the widget and insert fresh system information."""
    widget.config(state=tk.NORMAL)  # make it editable temporarily
    widget.delete("1.0", tk.END)
    widget.insert(tk.END, collect_system_info())
    widget.config(state=tk.DISABLED)  # read‑only again


def launch_gui() -> None:
    """Create the main window and start the Tkinter event loop."""
    root = tk.Tk()
    root.title("System Information")
    # Reasonable default size – user can resize freely
    root.geometry("850x600")

    # ScrolledText widget for the (potentially long) output
    txt = scrolledtext.ScrolledText(root, wrap=tk.WORD, font=("Consolas", 10))
    txt.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

    # Refresh button
    btn = tk.Button(root, text="Refresh", command=lambda: _refresh_text(txt))
    btn.pack(side=tk.BOTTOM, pady=5)

    # Fill it once at startup
    _refresh_text(txt)

    root.mainloop()


# ----------------------------------------------------------------------
# Entry point
# ----------------------------------------------------------------------
if __name__ == "__main__":
    # ------------------------------------------------------------------
    # Ensure psutil is present – try to install automatically if missing
    # ------------------------------------------------------------------
    try:
        import psutil
    except ImportError:
        print("[INFO] The 'psutil' package is required but not installed.")
        print("[INFO] Attempting to install it now …")
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", "psutil"])
        except subprocess.CalledProcessError as e:
            sys.exit(f"Failed to install psutil: {e}")
        # After a successful install we can import it
        import psutil

    launch_gui()