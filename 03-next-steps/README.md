# Step 3 — where to go next

You've now used two of the three main ways people write eBPF:

- **bpftrace** — fast, scripty, great for ad-hoc tracing. This is what you
  reach for to answer a one-off question on a production box.
- **BCC** — Python + embedded C, compiled at runtime. Great for learning
  and for tools that need to ship as a single Python script, but it embeds
  a full clang/LLVM toolchain and kernel headers in every deployment,
  which is heavy.

The third, and what almost all serious eBPF projects use today, is:

- **libbpf + CO-RE (Compile Once – Run Everywhere)** — you compile your C
  eBPF program *once* into a portable object file (using the BTF info you
  already have at `/sys/kernel/btf/vmlinux` on this box), and libbpf
  relocates field offsets at load time on whatever kernel it ends up
  running on. No clang needed on the target machine, no kernel headers.
  This is how tools like Cilium, Falco, and `bpftool` itself are built.

### If you want to go further

- **[libbpf-bootstrap](https://github.com/libbpf/libbpf-bootstrap)** — the
  standard starting template for a CO-RE project (`minimal`, `bootstrap`,
  and `uprobe` examples). Clone it on this box and build `minimal` — you
  already have clang, libbpf-dev, and BTF, so it should build out of the
  box.
- **Rewrite `execsnoop.py` using `BPF_RINGBUF_OUTPUT`** instead of
  `BPF_PERF_OUTPUT` — the modern ring-buffer map, more efficient and the
  one used in new code.
- **`bpftool prog list` / `bpftool map list`** — inspect what's actually
  loaded in the kernel right now while your scripts from steps 1-2 are
  running, in another SSH session.
- **Book**: *Learning eBPF* by Liz Rice (O'Reilly) — short, free sample
  chapters online, written for exactly this "I know the concepts, show me
  the real toolchain" stage.
- **Real tools to read the source of** once this feels comfortable:
  `execsnoop`, `opensnoop`, `tcplife` from the
  [bcc/tools](https://github.com/iovisor/bcc/tree/master/tools) directory —
  you already have them installed as `execsnoop-bpfcc` etc., try running
  them and then read how they're implemented.
