"""Local device viewer. The default session uses only built-in examples."""

import argparse
import ipaddress
import queue
import threading
import tkinter as tk
from tkinter import messagebox, scrolledtext, ttk


EXAMPLES = ("Two devices", "No devices", "Simulated error")
MIN_PREFIX = 24
MAX_ADDRESSES = 2 ** (32 - MIN_PREFIX)


def sample_devices(example):
    if example == "Two devices":
        return [
            {"ip": "192.0.2.10", "mac": "02:00:00:00:00:10"},
            {"ip": "192.0.2.20", "mac": "02:00:00:00:00:20"},
        ]
    if example == "No devices":
        return []
    if example == "Simulated error":
        raise RuntimeError("Simulated failure. Select another example to try again.")
    raise ValueError("Select a sample scenario.")


def scan_network(ip_range):
    from scapy.all import ARP, Ether, srp

    arp_request = ARP(pdst=ip_range)
    ether = Ether(dst="ff:ff:ff:ff:ff:ff")
    packet = ether / arp_request
    result = srp(packet, timeout=3, verbose=False)[0]

    devices = []
    for sent, received in result:
        devices.append({'ip': received.psrc, 'mac': received.hwsrc})

    return devices


def network_input(address, bits):
    address, bits = address.strip(), bits.strip()
    if not address or not bits:
        raise ValueError("Enter both the IPv4 network address and prefix length.")
    if not bits.isascii() or not bits.isdecimal() or len(bits) > 2 or int(bits) > 32:
        raise ValueError(f"Use a prefix length from {MIN_PREFIX} to 32.")
    try:
        network = ipaddress.IPv4Network((address, int(bits)), strict=True)
    except ValueError:
        raise ValueError("Enter the IPv4 network address for that prefix.") from None
    if network.num_addresses > MAX_ADDRESSES:
        raise ValueError(f"Range too large. The limit is {MAX_ADDRESSES} addresses per request.")
    return network


def collect(source, selection, replies):
    """Keep all Tk calls on the main thread."""
    try:
        rows = source(selection)
    except ImportError:
        replies.put(([], "A component is unavailable. Check the setup in README.md."))
    except Exception as error:
        message = str(error) if source is sample_devices else "Live scan failed. No results available."
        replies.put(([], message))
    else:
        replies.put((rows, None))


class DeviceViewer:
    def __init__(self, root, *, live=False):
        self.root = root
        self.live = live
        self.closed = False
        self.poll_id = None
        self.replies = queue.Queue()
        root.protocol("WM_DELETE_WINDOW", self.close)
        mode = "Live network" if live else "Offline demo"
        root.title(f"Network Recon Tool — {mode}")
        frame = ttk.Frame(root, padding=16)
        frame.pack(fill="both", expand=True)
        frame.columnconfigure(0, weight=1)
        frame.rowconfigure(3, weight=1)
        heading = ("Live network · Only scan networks you have permission to inspect."
                   if live else "Offline demo · Sample data only. No network activity.")
        ttk.Label(frame, text=heading, font="TkHeadingFont").grid(row=0, sticky="w")

        controls = ttk.Frame(frame)
        controls.grid(row=1, sticky="ew", pady=(16, 12))
        controls.columnconfigure(1, weight=1)
        if live:
            ttk.Label(controls, text="IPv4 network").grid(row=0, column=0)
            self.address = ttk.Entry(controls, width=17)
            self.address.grid(row=0, column=1, sticky="ew", padx=8)
            ttk.Label(controls, text=f"Prefix ({MIN_PREFIX}–32)").grid(row=0, column=2)
            self.bits = ttk.Entry(controls, width=5)
            self.bits.grid(row=0, column=3, padx=8)
            self.inputs = (self.address, self.bits)
        else:
            ttk.Label(controls, text="Example").grid(row=0, column=0)
            self.example = ttk.Combobox(controls, values=EXAMPLES, state="readonly")
            self.example.current(0)
            self.example.grid(row=0, column=1, sticky="ew", padx=8)
            self.inputs = (self.example,)
        self.action = ttk.Button(controls, text="Review scan…" if live else "Run example",
                                 command=self.start)
        self.action.grid(row=0, column=4)
        self.inputs[0].focus_set()
        self.prompt = ("Enter a network address and prefix to review the request." if live
                       else "Select an example and choose Run example.")
        self.status = tk.StringVar(root, value=self.prompt)
        ttk.Label(frame, textvariable=self.status, wraplength=470).grid(
            row=2, sticky="w", pady=(0, 8))
        self.results = scrolledtext.ScrolledText(
            frame, width=60, height=14, font="TkFixedFont", wrap="none",
            state="disabled", padx=10, pady=8)
        self.results.grid(row=3, sticky="nsew")
        if live:
            self.progress = ttk.Progressbar(frame, mode="indeterminate")
            self.progress.grid(row=4, sticky="ew", pady=(8, 0))
        self.values = [tk.StringVar(root, value=widget.get()) for widget in self.inputs]
        for widget, value in zip(self.inputs, self.values):
            widget.configure(textvariable=value)
            value.trace_add("write", self.input_changed)
        root.update_idletasks()
        root.minsize(root.winfo_reqwidth(), root.winfo_reqheight() // 2)

    def input_changed(self, *_):
        self.show_results([])
        self.status.set(self.prompt)

    def show_results(self, rows):
        self.results.configure(state="normal")
        self.results.delete("1.0", "end")
        if rows:
            lines = [f"{'IP address':<20}MAC address"]
            lines.extend(f"{row['ip']:<20}{row['mac']}" for row in rows)
            self.results.insert("1.0", "\n".join(lines))
        self.results.configure(state="disabled")

    def set_busy(self, value):
        for widget in (*self.inputs, self.action):
            widget.state(["disabled" if value else "!disabled"])
        if self.live:
            if value:
                self.progress.start()
            else:
                self.progress.stop()

    def start(self):
        if self.closed or self.action.instate(["disabled"]):
            return
        self.show_results([])
        if self.live:
            try:
                network = network_input(self.address.get(), self.bits.get())
            except ValueError as error:
                self.status.set(str(error))
                return
            selection = str(network)
            count = network.num_addresses
            if not messagebox.askyesno(
                "Confirm live network activity",
                f"Send real network traffic to {selection}?\n"
                f"This range covers {count} {'address' if count == 1 else 'addresses'}.\n\n"
                "Continue only if you have permission to inspect this network.",
                default=messagebox.NO, parent=self.root,
            ):
                self.status.set("Cancelled. No network traffic sent.")
                return
            source = scan_network
        else:
            selection = self.example.get()
            source = sample_devices
        self.set_busy(True)
        self.status.set("Live scan in progress…" if self.live else "Loading sample data…")
        try:
            threading.Thread(target=collect, args=(source, selection, self.replies),
                             daemon=True).start()
        except RuntimeError:
            self.set_busy(False)
            self.status.set("Unable to start. Please try again.")
            return
        self.poll_id = self.root.after(50, self.poll)

    def poll(self):
        self.poll_id = None
        try:
            rows, error = self.replies.get_nowait()
        except queue.Empty:
            self.poll_id = self.root.after(50, self.poll)
            return
        self.set_busy(False)
        self.show_results(rows)
        if error:
            self.status.set(error)
        elif not rows:
            self.status.set("No devices responded." if self.live else "This example has no devices.")
        else:
            label = "Live results" if self.live else "Sample results"
            self.status.set(f"{label} · {len(rows)} device{'s' if len(rows) != 1 else ''}")

    def close(self):
        self.closed = True
        if self.poll_id is not None:
            self.root.after_cancel(self.poll_id)
            self.poll_id = None
        if self.live:
            self.progress.stop()
        self.root.destroy()


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--live", action="store_true", help="Enable the live network form.")
    args = parser.parse_args()
    root = tk.Tk()
    DeviceViewer(root, live=args.live)
    root.mainloop()


if __name__ == "__main__":
    main()
