# A Formal Analysis of the SecureDrop Protocol

This repository contains the Tamarin models for the [SecureDrop Protocol][securedrop-protocol], based on [prior work by Luca Maier][lumaier]. For background on this project, see the [`freedomofpress/securedrop-protocol`][securedrop-protocol] repository.

The proofs have been constructed using the Tamarin prover, version 1.12, and Maude version 3.5.
The GUI can be started on your local machine with the command `make interactive` if Tamarin is installed.

## Model scope

The [specification] is the authoritative description of the SecureDrop
Protocol's design, behavior, and intended security properties. This model
attempts to follow the specification as closely as possible, with the following
exceptions and limitations.

### Modeling assumptions and decisions

- **We model only a "harvest now, decrypt later"–style quantum adversary.**
  Specifically, `PrePQAttack` forces all honest activity before `PQAttack`, so
  post-quantum authentication is out of scope.

- **In several places, we overapproximate a malicious server.** For example,
  clients write messages directly to the server, and they broadcast their public
  keys on the (Dolev–Yao) network rather than relaying them through the server.

- **Otherwise, client/server communications are assumed to take place over the
  confidential and authenticated channel** provided by a Tor onion service.

- **SD-APKE and SD-PKE are idealized under restrictions.** In particular, an
  SD-APKE key is one key, not a tuple of its DH-AKEM and ML-KEM component keys.

- **We do not model the generation of decoy challenges up to the server's
  configured `MAX_MESSAGES`** or the server's rejection of new messages submitted
  near and at that limit.

- **We do not model wire formats** or parsing/verification beyond what's
  provided by equational theories for signatures and encryption.

### Known limitations

See the [`formal analysis`][formal-analysis] tag in the main SecureDrop Protocol
repository for planned changes and fixes. Beyond these tasks, we will revisit
the following limitations as needed:

- We model only single-trace properties, excluding privacy-related
  hyperproperties such as unlinkability.

- We model messages as addressed only from a given sender to a given (single)
  recipient.

- Key epochs are identified by opaque values. Without arithmetic over them, we do not model:
  - journalists' provisioning of keys for future epochs;
  - clients' tolerance for clock skew; or
  - the duration of retention of either messages (by the server) or the keys
    needed to decrypt them (by journalists).

- We do not model the lifecycle of FPF's endorsement of a SecureDrop instance
  with its own signing key or the bindings this endorsement enables downstream.

- We do not model revocation of journalists (by the newsroom) or of long-term
  keys (by any party).

## Setup

To verify constructed proofs, you must install Tamarin at version 1.12.
We refer to the [official documentation](https://tamarin-prover.com/manual/master/book/002_installation.html) for installation instructions.
Add `tamarin-prover` to your `PATH`, or provide its path to `make` using the `TAMARIN_RELEASE` environment variable.

If you want to explore the model in interactive mode or construct proofs, you must also install [python 3](https://www.python.org/downloads/).

A containerized environment is also available, for example via Docker:

```bash
docker build --tag tamarin hpc
docker run --rm --volume "$PWD:/workspace" tamarin --version
```

## Repository structure

| File               | Description                                                                                         |
| ------------------ | --------------------------------------------------------------------------------------------------- |
| `parts/`           | Models for cryptographic primitives, the secure channel, and the epoch clock.                       |
| `proof/*`          | Proofs for each lemma that has a prefix matching the respective file name.                          |
| `oracle.py`        | Custom heuristics for proof search. You may need to make this executable with `chmod +x oracle.py`. |
| `securedrop.spthy` | Protocol model file.                                                                                |

## Proof construction and verification

To construct proofs, run `make proof/PREFIX.spthy`.
The file will contain proofs for all lemmas that have a prefix `PREFIX`.
You can verify stored proofs, run `make proof/PREFIX.log`.
This will verify the proof stored in `proof/PREFIX.spthy`, and store the Tamarin log in `proof/PREFIX.log`.

### Computation cost

Constructing and verifying proofs is computationally quite expensive.
We note approximate computation cost below, which were obtained by timing proof verification on two machines:

- Machine A: Ubuntu 24.04, with 252 GB of memory, and two Intel Xeon E5-2650 v4 CPUs (48 threads).
- Machine B: Ubuntu 26.04, 32 GB of memory, a 200 GB swap file, and an 8-core virtual CPU.

Time format is `HH:MM:SS`.
Note that a large swap file is required as Tamarin can be quite inefficient in its use of virtual memory.
Tamarin traverses proofs using depth-first search and thus typically only needs access to the current proof path, but will store also all previous proofs and paths of lemmas already constructed.

| Machine | File                        | User     | System   | Elapsed  | Max Resident Set Size |
| ------- | --------------------------- | -------- | -------- | -------- | --------------------- |
| A       | `proof/Agreement_.spthy`    | 04:30:08 | 01:13:10 | 01:38:39 | 102.6 GB              |
| A       | `proof/Auto_.spthy`         | 12:18:53 | 03:25:39 | 05:17:23 | 165.8 GB              |
| A       | `proof/Easy_.spthy`         | 08:25:13 | 02:10:56 | 03:12:20 | 126.5 GB              |
| A       | `proof/Executability.spthy` | 05:01:33 | 01:20:19 | 01:59:56 | 107.4 GB              |
| A       | `proof/Secrecy_.spthy`      | 04:44:56 | 01:18:35 | 01:44:26 | 112.1 GB              |
| B       | `proof/Agreement_.spthy`    | 01:49:00 | 00:28:34 | 01:06:07 | 30 GB                 |
| B       | `proof/Auto_.spthy`         | 05:08:43 | 02:42:43 | 07:22:20 | 30 GB                 |
| B       | `proof/Easy_.spthy`         | 03:37:03 | 01:46:27 | 04:39:35 | 30 GB                 |
| B       | `proof/Executability.spthy` | 01:55:26 | 00:37:20 | 01:27:26 | 30 GB                 |
| B       | `proof/Secrecy_.spthy`      | 01:49:26 | 00:28:22 | 01:06:19 | 30 GB                 |

### Running on HPC

If you have access to an HPC cluster with Slurm, you can construct and verify
proofs inside a container under either Podman (default) or Apptainer. Run the
following from the root of this repository.

1. Build, push, and pin the container image:

   ```bash
   docker build --platform linux/amd64 --tag ghcr.io/<user>/tamarin:1.12.0 hpc
   docker push ghcr.io/<user>/tamarin:1.12.0
   export IMAGE=ghcr.io/<user>/tamarin@sha256:<digest>  # from "docker push"
   ```

2. Run the well-formedness checks:

   ```bash
   srun --nodes=1 --ntasks=1 --mem=10G --time=1:00:00 hpc/run.sh well-formed
   ```

3. Verify a proof:
   ```bash
   srun --nodes=1 --ntasks=1 --cpus-per-task=10 --mem=192G --time=12:00:00 hpc/run.sh N_THREADS=10 proof/Auto_.log
   ```

You can also run batch jobs to:

- Verify all proofs: `sbatch hpc/verify.sbatch`
- Reconstruct all proofs: `sbatch hpc/prove.sbatch`

#### Apptainer

To use Apptainer instead of Podman, build a `.sif` image and set `SIF` in place
of `IMAGE` in the `srun` and `sbatch` commands above:

```bash
apptainer build --fakeroot tamarin.sif hpc/tamarin.def
export SIF=$PWD/tamarin.sif
```

[formal-analysis]: https://github.com/freedomofpress/securedrop-protocol/issues?q=state%3Aopen+label%3A%22formal+analysis%22
[lumaier]: https://github.com/lumaier/securedrop-formalanalysis
[securedrop-protocol]: https://github.com/freedomofpress/securedrop-protocol
[specification]: https://github.com/freedomofpress/securedrop-protocol/blob/main/docs/protocol.md
