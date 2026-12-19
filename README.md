# Network Reconnaissance Tool

This Python desktop app displays IP and MAC addresses in a read-only results area.
It starts in **Offline demo** mode. The examples use fixed sample data and send no
network traffic.

**New here?** Follow the [step-by-step usage guide](USAGE.md) to launch the
app, check the sample results, review live-mode permissions and resolve common
setup problems.

## Try the demo

Use a desktop Python installation with Tkinter. The demo needs no third-party
packages. To check Tk support, run `python -m tkinter` and close the test window.
From the project directory, run the following command.

```sh
python network_recon.py
```

Select an example and choose **Run example**.

| Example | What to expect |
| --- | --- |
| Two devices | Two fictional IP and MAC address pairs appear. |
| No devices | The results area clears and the status says the example has no devices. |
| Simulated error | The status explains the simulated failure. Choose another example to recover. |

Changing the selection immediately clears the old results. You can resize the
window and select text in the results area.

## Live mode and permissions

**The default launch behavior has changed.** The live form is available only
with the explicit `--live` option. It requires Scapy and a system with permission
to send local network packets. Scapy loads only after confirmation. If it is
unavailable, the offline demo still works.

Use live mode only with explicit permission to inspect the selected network.
The form accepts an IPv4 network address and a prefix from 24 through 32.
It rejects host bits and ranges larger than 256 addresses. **Review scan**
shows the exact range and address count. The confirmation defaults to **No**.
Closing the window stops UI updates and cannot recall packets already sent.
An empty response does not establish that a network has no devices.

## Run the offline tests

Use Python 3.11 or newer with Tk and a desktop display. The tests exercise
hidden Tk windows and replace the live network function with a mock.

```sh
python -m unittest -v test_network_recon
```

See [the review and follow-up plan](REVIEW.md) for test coverage and open work.
