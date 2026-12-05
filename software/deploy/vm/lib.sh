# Shared by vm.sh and drills.sh (sourced, not run).

# limit SECONDS CMD...: run CMD, kill it if it is still running after SECONDS (exit 124).
# A dropped SSH link can leave `multipass exec` waiting forever, and macOS has no `timeout`.
# The command stays in the foreground group, so Ctrl-C still reaches it.
limit() {
  perl -e '
    my $secs = shift;
    my $pid = fork() // die "fork: $!";
    if (!$pid) { exec @ARGV; exit 127 }
    $SIG{ALRM} = sub { kill "KILL", $pid; waitpid $pid, 0;
                       print STDERR "timed out after ${secs}s: @ARGV\n"; exit 124 };
    alarm $secs;
    waitpid $pid, 0;
    exit($? & 127 ? 128 + ($? & 127) : $? >> 8);
  ' "$@"
}

# vm_exec NAME CMD...: `multipass exec` that is safe to redirect. Multipass 1.17.2 on macOS never
# exits if it has output to write to /dev/null, so both streams go through pipes of our own.
# The exit status is the command's (the callers set pipefail).
vm_exec() {
  { { multipass exec "$@" 2>&1 1>&3 3>&- | cat >&2 3>&-; } 3>&1 | cat; }
}

# the same with a time limit: vm_exec_limit SECONDS NAME CMD...
vm_exec_limit() {
  local secs="$1"; shift
  { { limit "$secs" multipass exec "$@" 2>&1 1>&3 3>&- | cat >&2 3>&-; } 3>&1 | cat; }
}
