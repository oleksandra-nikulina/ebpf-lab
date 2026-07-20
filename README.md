# ebpf-lab

A hands-on intro to eBPF in three small steps. Run everything on the Ubuntu
EC2 box (`ssh -i ~/Downloads/ebpf-lab.pem ubuntu@<IP>`) — eBPF needs a real
Linux kernel, it won't run on macOS.

## What is eBPF, in one paragraph

eBPF lets you load small, sandboxed programs into the Linux kernel that run
when specific events happen — a syscall, a function call, a network packet
arriving, a scheduler decision. Before your program is loaded, the kernel's
**verifier** statically checks it can't crash, loop forever, or read memory
it shouldn't. Your program can talk to userspace through **maps** (kernel-side
key/value stores, hash tables, or ring buffers). That's the whole model:
*attach to an event → run a tiny sandboxed program → share data via a map*.

## The three steps

| Dir | Tool | What you learn |
|---|---|---|
| [`01-bpftrace/`](01-bpftrace/) | bpftrace | The concepts (probes, filters, maps) via one-line scripts, no compiling |
| [`02-bcc-execsnoop/`](02-bcc-execsnoop/) | BCC (Python + C) | What's actually happening under bpftrace's hood: a real eBPF C program, loaded and attached by hand |
| [`03-next-steps/`](03-next-steps/) | — | Where to go after this: CO-RE, libbpf, ring buffers, real tools to read |

Do them in order — each one explains what the previous layer was hiding.

## Getting the code onto the box

From your Mac:
```bash
scp -i ~/Downloads/ebpf-lab.pem -r /Users/alexn/projects/ebpf-lab ubuntu@<IP>:~
ssh -i ~/Downloads/ebpf-lab.pem ubuntu@<IP>
cd ebpf-lab
```

## When you're done

Terminate the EC2 instance from the AWS console (or `Stop` if you want to
come back to it later — stopped instances don't charge for compute, only
for the EBS volume).
