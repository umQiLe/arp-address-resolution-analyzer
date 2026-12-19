# Network Reconnaissance Tool

This Python desktop app displays IP and MAC addresses in a read-only results area.
It starts in **Offline demo** mode. The examples use fixed sample data and send no
network traffic.

**Setting up live mode?** Start with the [Windows setup](USAGE.md#windows-powershell)
or [macOS and Linux setup](USAGE.md#macos-and-linux). The [walkthrough](USAGE.md)
also covers the demo, interpreting results and common errors.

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

## Install Scapy for live mode

On **Windows**, install the [Npcap runtime](https://npcap.com/#download)
separately. Follow the [driver instructions](USAGE.md#windows-powershell)
and check that `sc.exe query npcap` reports `RUNNING`. Installing Scapy with
pip does not install this Windows driver.

From the folder containing `requirements.txt`, run these commands in PowerShell
with Python 3.11 or newer. Replace `py -3` with `python` if needed. Skip the
first line if you already created this project's virtual environment.

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -c "import scapy; print(scapy.__version__)"
```

Expect `No broken requirements found.` and `2.7.0`. These check the Python
package only. See [setup troubleshooting](USAGE.md#troubleshooting) if either
check fails or the driver is missing.

On **macOS or Linux**, use the [Unix commands](USAGE.md#macos-and-linux).

## Live mode and permissions

On Windows, open the live form with the same interpreter that passed the checks.

```powershell
.\.venv\Scripts\python.exe network_recon.py --live
```

Use live mode only with explicit permission to inspect the selected network.
The form accepts an IPv4 network address and a prefix from 24 through 32.
It rejects host bits and ranges larger than 256 addresses. **Review scan**
shows the exact range and address count. The confirmation defaults to **No**.
Closing the window stops UI updates and cannot recall packets already sent.
An empty response does not establish that a network has no devices.

## Run the offline tests

Use Python 3.11 or newer with Tk and a desktop display. The tests exercise
hidden Tk windows and replace the live network function with a mock. From
PowerShell with the project environment, run the following command.

```powershell
.\.venv\Scripts\python.exe -m unittest -v test_network_recon
```

For the demo without a virtual environment, use
`python -m unittest -v test_network_recon`. The [test instructions](USAGE.md#check-the-installation)
also include the macOS and Linux command.

See [the review and follow-up plan](REVIEW.md) for test coverage and open work.
