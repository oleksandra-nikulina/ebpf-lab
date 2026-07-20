# Step 1 — bpftrace

bpftrace is a high-level scripting language for eBPF — think "awk for the
kernel". It compiles your script to an eBPF program for you, so you can
learn the *concepts* before dealing with raw C and the verifier.

Every bpftrace script is one or more of these:

```
probe /filter/ { action }
```

- **probe** — the kernel event you're attaching to, e.g.
  `tracepoint:syscalls:sys_enter_execve` (a stable kernel tracepoint) or
  `kprobe:do_sys_open` (a raw kernel function, less stable across versions).
- **filter** (optional) — a condition, e.g. `/pid == 1234/`.
- **action** — what to run when the event fires: print something, or update
  a map.

Run each script with `sudo` (loading eBPF programs requires root or
`CAP_BPF`):

## `hello.bt` — trace every process being exec'd

```bash
sudo bpftrace 01-bpftrace/hello.bt
```
Open another SSH session and run `ls` a few times — watch it show up.

## `count_syscalls.bt` — aggregate with a map

```bash
sudo bpftrace 01-bpftrace/count_syscalls.bt
```
Let it run a few seconds, then Ctrl-C. bpftrace prints the `@` map — a
live histogram of syscall counts per process, built entirely in-kernel.
This is the same idea BCC's `BPF_PERF_OUTPUT`/hash maps use, just with
much less ceremony.

## `opensnoop.bt` — trace file opens, with a filter

```bash
sudo bpftrace 01-bpftrace/opensnoop.bt
```
Then in another session: `cat /etc/hostname`. Notice the filter on `comm`
so you don't get flooded by bpftrace's own file access.

## Exercise

Modify `opensnoop.bt` to only show opens by a specific `pid` (find yours
with `echo $$` in the shell you want to watch). This is exactly the
`/filter/` syntax from the table above.
