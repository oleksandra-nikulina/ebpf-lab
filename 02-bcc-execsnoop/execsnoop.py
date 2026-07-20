#!/usr/bin/env python3
"""Mini execsnoop: logs every execve() call system-wide with PID and filename."""

from bcc import BPF

bpf_text = """
#include <uapi/linux/ptrace.h>
#include <linux/sched.h>

struct data_t {
    u32 pid;
    char comm[TASK_COMM_LEN];
    char fname[64];
};

BPF_PERF_OUTPUT(events);

TRACEPOINT_PROBE(syscalls, sys_enter_execve)
{
    struct data_t data = {};

    data.pid = bpf_get_current_pid_tgid() >> 32;
    bpf_get_current_comm(&data.comm, sizeof(data.comm));
    bpf_probe_read_user_str(&data.fname, sizeof(data.fname), (void *)args->filename);

    events.perf_submit(args, &data, sizeof(data));
    return 0;
}
"""

# TRACEPOINT_PROBE is a BCC macro: it auto-attaches to the
# syscalls:sys_enter_execve tracepoint as soon as the BPF object below
# is constructed, so no explicit attach_*() call is needed here.
b = BPF(text=bpf_text)


def print_event(cpu, data, size):
    event = b["events"].event(data)
    print(f"{event.pid:<7} {event.comm.decode():<16} {event.fname.decode()}")


b["events"].open_perf_buffer(print_event)

print(f"{'PID':<7} {'COMM':<16} {'FILENAME'}")
print("Tracing execve()... Ctrl-C to stop.")

while True:
    try:
        b.perf_buffer_poll()
    except KeyboardInterrupt:
        exit()
