# Using Network Recon Tool

Start with the **Offline demo**. You can try every example without installing
Scapy, granting special permissions or sending network traffic.

For live mode, jump to [Windows](#windows-powershell) or
[macOS and Linux](#macos-and-linux). If Scapy is already installed, follow
[the existing installation checks](#already-have-scapy).

## 1. Open the project

Open the folder containing `network_recon.py` and `requirements.txt` in a terminal. On Windows, open
that folder in File Explorer, type `powershell` in the address bar and press
Enter. Run each command below in that terminal.

Use a [desktop Python installation](https://www.python.org/downloads/) with
Tkinter. Choose Python 3.11 or newer for the tests. The project was tested
with Python 3.12 on Windows. If the two files above are missing, check that
you have the [updated project](https://github.com/umQiLe/network-recon-tool/tree/codex/offline-review).

```sh
python --version
python -c "import tkinter as tk; print(tk.TkVersion)"
```

The first command prints your Python version. The second prints the Tk version,
such as `8.6`. If your Python launcher is `py` on Windows or `python3` on macOS
or Linux, substitute it for the standalone `python` command. Keep explicit
paths to the virtual environment's interpreter as written.

## 2. Run the offline demo

```sh
python network_recon.py
```

1. Check that the window title says **Offline demo**.
2. Select **Two devices** and click **Run example**.
3. Look for **Sample results · 2 devices** and these fictional entries.

   | IP address | MAC address |
   | --- | --- |
   | `192.0.2.10` | `02:00:00:00:00:10` |
   | `192.0.2.20` | `02:00:00:00:00:20` |

4. Select **No devices**. The previous rows disappear immediately. Click
   **Run example** to see the empty-result message.
5. Run **Simulated error**. The failure message is intentional. Switch back to
   **Two devices** and run it again to confirm the app recovers.

The results area is read-only. You can select text for copying. Changing an
input or closing the window clears the displayed results. The app has no
automatic save or history feature.

## 3. Install Scapy for live mode

The app uses [Scapy 2.7.0](https://pypi.org/project/scapy/2.7.0/). The
[requirements file](requirements.txt) pins the version and the published wheel
hash. Package installation needs access to PyPI or an approved package mirror.
The following commands keep packages in `.venv` inside the project. You can
run them without activating the environment or changing PowerShell policy.

### Windows PowerShell

**A. Check the Windows driver.** Scapy needs the Npcap runtime for this
app's live mode. In PowerShell, run the following command.

```powershell
sc.exe query npcap
```

- **RUNNING** means the driver is active. Continue to step B.
- **Error 1060** means Windows cannot find the Npcap service. Follow the
  installation steps below.
- **STOPPED** or **Access denied** means the check needs attention. Follow the
  [Npcap driver guidance](https://npcap.com/guide/npcap-users-guide.html)
  or ask your administrator to check the installation.

If the driver is missing, install it once per computer.

1. Open the [official Npcap downloads](https://npcap.com/#download) and
   choose the **Npcap installer**. The SDK is for developers building software
   against Npcap and is unnecessary here.
2. Run the installer with administrator approval. Follow your organization's
   licensing and access policies. [Scapy's Windows instructions](https://scapy.readthedocs.io/en/stable/installation.html#windows)
   recommend leaving **WinPcap API-compatible Mode** unchecked. This app
   needs no optional raw Wi-Fi support.
3. Finish the installer, restart if prompted, and run `sc.exe query npcap`
   again. Check for **RUNNING** before relying on live mode.

**B. Install the Python package.** You can do this even while waiting for
the driver. Run the first command once. Use `python -m venv .venv` instead
if your system has `python` but no `py` launcher.

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

**C. Verify the same interpreter you will use to launch the app.**

```powershell
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -c "import scapy, tkinter; print('Scapy', scapy.__version__, 'Tk', tkinter.TkVersion)"
```

Expect `No broken requirements found.` and a line like `Scapy 2.7.0 Tk 8.6`.
The Tk version may differ. A passing Python check cannot verify Npcap or your
account's permission to use it.

**D. Open the form.** After setup, this is the only command you need each
time you return to the project folder.

```powershell
.\.venv\Scripts\python.exe network_recon.py --live
```

### macOS and Linux

Use a desktop session with Python 3.11 or newer, Tkinter and `venv`. For
example, Debian and Ubuntu provide `python3-tk` and `python3-venv` as separate
packages. Npcap is Windows-specific. Scapy supports native packet access on
these platforms. See the [platform notes](https://scapy.readthedocs.io/en/stable/installation.html#platform-specific-instructions)
for optional libpcap support.

```sh
python3 -m venv .venv
./.venv/bin/python -m pip install -r requirements.txt
./.venv/bin/python -m pip check
./.venv/bin/python -c "import scapy, tkinter; print('Scapy', scapy.__version__, 'Tk', tkinter.TkVersion)"
```

Expect the same Scapy version and dependency check as on Windows. Open the
form with the project interpreter.

```sh
./.venv/bin/python network_recon.py --live
```

### Already have Scapy?

If this project already has a working `.venv`, skip its creation and rerun
the install and verification commands for your platform. For another existing
environment, run this check with the interpreter you normally use.

```sh
python -c "import sys, scapy, tkinter; print(sys.executable); print(scapy.__version__, tkinter.TkVersion)"
```

If it prints `2.7.0` and a Tk version, use that same Python executable for
the app. On Windows, still perform the Npcap check. If the version differs
or the import fails, use the project environment above to avoid altering
packages used by other applications.

## 4. Review the live form

Use this mode only for a local network you have explicit permission to inspect.
Opening the form sends no traffic. Enter the approved **IPv4 network** address
and the **Prefix** length in separate fields. Use the network's base address
and enter the prefix as a number without a slash. The app accepts prefixes
from 24 through 32 and limits each request to 256 addresses.

Choose **Review scan…** and check the full range and address count against
your authorization. **No** is the default and cancels without sending traffic.
Choose **Yes** only for an approved request. This starts real network activity.
The controls stay disabled until the request finishes.

The address count is the size of the selected range. The results show only
responses received. **No devices responded** does not prove the network is
empty. Closing the window cannot recall traffic already sent.

## Troubleshooting

| What you see | What to do |
| --- | --- |
| Python command unavailable | Try `py -3 --version` on Windows or `python3 --version` on macOS and Linux. If neither launcher works, install Python and reopen the terminal. |
| Python cannot open `network_recon.py` | Reopen the terminal in the folder containing the script. |
| Cannot find `requirements.txt` | Check that you opened the project folder and have the updated branch. |
| No module named `pip` | Run `.\.venv\Scripts\python.exe -m ensurepip --upgrade` on Windows or `./.venv/bin/python -m ensurepip --upgrade` on macOS or Linux, then retry the install. |
| No module named `scapy` | Run the install command with the same interpreter used to launch the app. A separate global installation is invisible to a new virtual environment. |
| Scapy installed but a packet-capture provider is missing | On Windows, check Npcap in step A. Restart the app after installing the driver. |
| Package download fails or the hash differs | Stop the installation. Check the approved package source and retry with the original requirements file. Keep hash verification enabled. |
| Missing `tkinter` or no display | Use a Python installation with Tk support in a graphical desktop session. |
| Only sample data appears | This is the default demo. The title identifies the active mode. |
| Invalid network or range too large | Check the approved network address and prefix. Cancel if the approved scope is unclear. |
| A component is unavailable | Check that the selected Python environment has Scapy for live use. You can still run the offline demo. |
| Live scan failed | Check with your network administrator about local packet access. Previous results are cleared after a failure. |

## Check the installation

Close the app and run the offline test suite from the same directory. On
Windows with the project environment, use the following command.

```powershell
.\.venv\Scripts\python.exe -m unittest -v test_network_recon
```

On macOS or Linux with the project environment, run the following command.

```sh
./.venv/bin/python -m unittest -v test_network_recon
```

For a demo-only installation, use `python -m unittest -v test_network_recon`.
The suite opens hidden Tk windows and substitutes dummy responses for network
activity. A successful run reports nine tests and ends with `OK`. It does not
verify live network access. See [the review plan](REVIEW.md) for remaining work.
