# Step 2 — BCC: write a real eBPF program

bpftrace hid three things from you. This step shows all of them:

1. **The eBPF program is real C**, compiled by clang/LLVM to eBPF bytecode.
2. **The kernel verifier** checks that bytecode before it's allowed to load —
   try breaking the program (see Exercise) and watch it get rejected.
3. **Data crosses the kernel/userspace boundary through an explicit map** —
   here, a perf ring buffer (`BPF_PERF_OUTPUT`) — not magic.

## Run it

```bash
sudo python3 02-bcc-execsnoop/execsnoop.py
```
In another session, run a few commands (`ls`, `whoami`, `cat foo`). You'll
see each one logged with its PID and command name — you just wrote
`execsnoop`.

## How it works

- `bpf_text` is a C program. `BCC` hands it to clang, which compiles it to
  eBPF bytecode and loads it into the kernel via the `bpf()` syscall.
- `struct data_t` is the shape of one "event" — this struct is filled out
  *inside the kernel* and copied to userspace.
- `BPF_PERF_OUTPUT(events)` declares a perf-buffer map named `events`. The
  kernel side calls `events.perf_submit()` to push a struct into it; the
  Python side calls `open_perf_buffer()` + `perf_buffer_poll()` to read
  them back out. This is the classic (older) way of streaming events; the
  ring-buffer map (`BPF_RINGBUF_OUTPUT`) is the modern equivalent — see
  step 3.
- `TRACEPOINT_PROBE(syscalls, sys_enter_execve)` is a BCC macro that
  attaches your function to the `syscalls:sys_enter_execve` tracepoint —
  the exact same stable tracepoint the bpftrace script in step 1 used —
  and BCC auto-attaches it as soon as `BPF(text=...)` runs, no explicit
  `attach_*()` call needed. Tracepoint args (`args->filename` etc.) come
  pre-parsed into a typed struct, so you don't touch raw registers.
- `bpf_probe_read_user_str()` is required (rather than just dereferencing
  the pointer) because `filename` is a *userspace* pointer — the verifier
  won't let a kernel eBPF program read arbitrary userspace memory without
  this explicit, bounds-checked helper.

**Why not a kprobe on `execve` directly?** The first version of this
script attached a kprobe to `execve` and read `filename` straight out of
the function signature — and got empty strings back. On modern kernels,
syscalls are wrapped (`__x64_sys_execve` takes one `pt_regs*`, not the
syscall's real arguments in registers), so a naive kprobe sees the wrong
thing. Tracepoints don't have this problem — they're a stable, kernel-
maintained ABI for exactly this kind of tracing, which is why real tools
(and this one) prefer them over kprobes wherever a tracepoint exists.

## Exercises

1. **Break the verifier on purpose.** Comment out the
   `bpf_probe_read_user_str` call and instead try
   `data.fname[0] = *(char *)args->filename;` (a raw pointer deref).
   Rerun — the program will fail to load with a verifier error. This is
   the safety net eBPF is built around.
2. **Add the parent PID.** `bpf_get_current_pid_tgid()` gives you the
   current PID; look up `bpf_get_current_task()` +
   `struct task_struct` field access (or simpler: just add
   `u32 ppid = 0;` and use the `PT_REGS_PARM*` args) and print it alongside
   `pid`.
3. **Filter by UID.** Add a `u32 uid` field, fill it with
   `bpf_get_current_uid_gid()`, and only `perf_submit` when it matches a
   UID you pass in from Python (hint: `BPF(text=bpf_text, cflags=[...])`
   or a `BPF_ARRAY` config map).
