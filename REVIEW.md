# Desktop app review and update plan

Reviewed [main at dfdab3b](https://github.com/umQiLe/network-recon-tool/tree/dfdab3b2a721236885918a6f44e70bfbcc3118b6).
Two independent reviews covered first use, accessibility, failure handling and
window lifecycle. The line numbers below refer to the original files.

## Findings and changes

| Priority | What a user could experience | Change in this branch |
| --- | --- | --- |
| High | The only action sent real traffic. Importing the app required Scapy and opened a window (`network_recon.py` lines 4, 27–35, 51–83). | Default to three offline examples. Defer the optional import. Require a separate live session, strict input validation and confirmation with the exact address count. |
| High | Repeated clicks started competing workers. A worker could still access widgets during shutdown (lines 27–48). | Allow one job at a time. Keep Tk work on the main thread, deliver results through a queue and cancel the pending UI callback on close. |
| Medium | Old rows survived failures and a successful empty response looked like a blank table (lines 19–45). | Clear rows on edits and new requests. Distinguish empty results, failures and cancellations. Use selectable read-only output, system fonts and a textual progress state. |
| Medium | The setup command referred to a missing dependency file (`README.md` lines 18–30). | Provide a standard-library demo path and a separate offline test command. |

The follow-up review caught stale rows after selection changes and the risk of
a very large range. This branch limits requests to 256 addresses. This is a
product safety choice. It does not establish authorization for any network.

## Verification

Windows, Python 3.12.14 and Tk 8.6. The nine offline tests cover import behavior,
invalid input, example transitions and recovery, input changes, overlapping
clicks and delayed close, oversized ranges, declined confirmation, mocked
dependency and worker failures, and failure to start a worker.

The tests drive Tk controls in hidden windows. The network function is replaced
with a mock for every GUI test. No device discovery, live packet capture or
driver compatibility testing was performed. The original ARP request and
response logic is unchanged.

## Next update

| Order | Work | Acceptance check |
| --- | --- | --- |
| 1 | Review the new launch behavior and scope limit with maintainers before release. | Release notes state that the demo starts by default, live use needs confirmation and prefixes shorter than 24 are rejected. |
| 2 | Exercise the visible interface with keyboard navigation, high contrast and 125% and 200% display scaling. | Focus stays visible, labels and status text fit, and all three examples can be run without a mouse. |
| 3 | Run the offline suite in Windows CI and on a second desktop platform with Tk. | All nine tests execute on both platforms with no Scapy installation. A missing display is reported as a setup failure. |
| 4 | Improve failure guidance using simulated errors for missing dependencies, denied access and unavailable devices. | Each case gives a distinct recovery message, clears stale rows and restores the controls without exposing raw system errors. |
