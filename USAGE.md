# Using Network Recon Tool

Start with the **Offline demo**. You can try every example without installing
Scapy, granting special permissions or sending network traffic.

## 1. Open the project

Open the folder containing `network_recon.py` in a terminal. On Windows, open
that folder in File Explorer, type `powershell` in the address bar and press
Enter. Run each command below in that terminal.

Use Python 3.11 or newer with Tkinter for the app and its tests. The project
was tested with Python 3.12 on Windows.

```sh
python --version
python -c "import tkinter as tk; print(tk.TkVersion)"
```

The first command prints your Python version. The second prints the Tk version,
such as `8.6`. If your Python launcher is `py` on Windows or `python3` on macOS
or Linux, substitute that command for `python` throughout this guide.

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

## 3. Understand the live form

Use this mode only for a local network you have explicit permission to inspect.
It requires Scapy in the same Python environment and a system configured to
allow local packet access. The offline demo works independently of this setup.

Close the demo and open the separate live form with the following command.

```sh
python network_recon.py --live
```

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
| Python command unavailable | Try the alternate launcher for your system or use the full path to your Python executable. |
| Python cannot open `network_recon.py` | Reopen the terminal in the folder containing the script. |
| Missing `tkinter` or no display | Use a Python installation with Tk support in a graphical desktop session. |
| Only sample data appears | This is the default demo. The title identifies the active mode. |
| Invalid network or range too large | Check the approved network address and prefix. Cancel if the approved scope is unclear. |
| A component is unavailable | Check that the selected Python environment has Scapy for live use. You can still run the offline demo. |
| Live scan failed | Check with your network administrator about local packet access. Previous results are cleared after a failure. |

## Check the installation

Close the app and run the offline test suite from the same directory.

```sh
python -m unittest -v test_network_recon
```

The suite opens hidden Tk windows and substitutes dummy responses for network
activity. A successful run reports nine tests and ends with `OK`. It does not
verify live network access. See [the review plan](REVIEW.md) for remaining work.
