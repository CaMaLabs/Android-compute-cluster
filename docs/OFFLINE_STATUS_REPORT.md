# Offline Compute Swarm status report

This utility is an operator-run, offline reporting addition. It does not change the controller, worker registrations, job permissions, or network configuration.

Use a saved JSON response from the existing owner-authorized experiment status interface: either the list response or a single experiment detail. Keep exports local if they contain sensitive research results.

```sh
python3 scripts/swarm_status_report.py experiment-status.json --storage /mnt/compute-swarm-data
```

The report distinguishes successful and terminal work, queued and leased units, failed experiments, and inconsistent counts. It includes local CPU count, load averages, available memory, and filesystem capacity. Per-worker throughput is included when present in the exported detail. GPU metrics are explicitly unknown in this version. Resource figures refer to the machine executing the report, not necessarily the controller. Experiment figures are snapshot data, not real-time observations.

No network access, credentials, job creation, background service, automatic deployment, or shell-command interface is added.
